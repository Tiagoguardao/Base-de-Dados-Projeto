#!/usr/bin/env python3
"""Normalize the X-Wines TSV file and build the SQLite database.

The source is read with pandas using an explicit tab separator. The script
validates the source, exports one UTF-8 CSV per relational table, creates the
SQLite schema, imports the cleaned tables and checks counts and foreign keys.

Usage:
    python3 data/build_database.py [input.tsv] [output.db] [schema.sql] [csv_folder]

Defaults (inside the data directory):
    4-XWines/X-Wines.tsv  Wines.db  schema.sql  csv
"""

from __future__ import annotations

import argparse
import ast
import os
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Callable, Iterable

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent


REQUIRED_COLUMNS = [
    "WineID",
    "WineName",
    "Type",
    "Elaborate",
    "Grapes",
    "Harmonize",
    "ABV",
    "Body",
    "Acidity",
    "Code",
    "Country",
    "RegionID",
    "RegionName",
    "WineryID",
    "WineryName",
    "Website",
    "Vintages",
]

TABLE_COLUMNS = {
    "COUNTRY": ["Code", "Country"],
    "REGION": ["RegionID", "Code", "RegionName"],
    "WINERY": ["WineryID", "Website", "WineryName"],
    "WINE": [
        "WineID",
        "RegionID",
        "WineryID",
        "ABV",
        "Body",
        "Type",
        "Elaborate",
        "WineName",
        "Acidity",
    ],
    "GRAPE": ["Grapes"],
    "HARMONIZATION": ["Harmonizes"],
    "VINTAGE": ["WineID", "Vintages"],
    "WINE-GRAPE": ["WineID", "Grapes"],
    "WINE-HARMONIZATION": ["WineID", "Harmonize"],
}


class DataValidationError(ValueError):
    """Raised when the source data cannot safely fit the relational model."""


def read_source(path: Path) -> pd.DataFrame:
    """Read the source as TSV and validate its scalar columns."""
    frame = pd.read_csv(
        path,
        sep="\t",
        dtype="string",
        encoding="utf-8-sig",
        keep_default_na=False,
        na_filter=False,
    )

    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise DataValidationError(
            f"Missing columns in {path}: {', '.join(missing)}"
        )

    frame = frame[REQUIRED_COLUMNS].copy()
    for column in frame.columns:
        frame[column] = frame[column].str.strip()

    mandatory = [column for column in REQUIRED_COLUMNS if column != "Website"]
    empty = [column for column in mandatory if frame[column].eq("").any()]
    if empty:
        raise DataValidationError(
            "Mandatory columns contain empty values: " + ", ".join(empty)
        )

    for column in ("WineID", "RegionID", "WineryID"):
        numeric = pd.to_numeric(frame[column], errors="raise")
        if (numeric % 1 != 0).any():
            raise DataValidationError(f"{column} contains a non-integer value")
        frame[column] = numeric.astype("int64")

    frame["ABV"] = pd.to_numeric(frame["ABV"], errors="raise").astype("float64")
    if (~frame["ABV"].between(0, 100)).any():
        raise DataValidationError("ABV must be between 0 and 100")

    if frame["WineID"].duplicated().any():
        duplicates = frame.loc[frame["WineID"].duplicated(), "WineID"].tolist()
        raise DataValidationError(f"Duplicate WineID values: {duplicates[:5]}")

    return frame


def validate_dependency(
    frame: pd.DataFrame, key: str, dependent_columns: Iterable[str]
) -> None:
    """Require one consistent entity description for every source key."""
    dependent_columns = list(dependent_columns)
    counts = frame.groupby(key, dropna=False)[dependent_columns].nunique(dropna=False)
    conflicts = counts.index[counts.gt(1).any(axis=1)].tolist()
    if conflicts:
        raise DataValidationError(
            f"Conflicting {dependent_columns} values for {key}: {conflicts[:5]}"
        )


def parse_list_cell(value: str, column: str, source_line: int) -> list[object]:
    """Parse one list-valued TSV cell without executing arbitrary code."""
    try:
        parsed = ast.literal_eval(value)
    except (SyntaxError, ValueError) as exc:
        raise DataValidationError(
            f"Line {source_line}, {column}: invalid list {value[:80]!r}"
        ) from exc

    if not isinstance(parsed, (list, tuple)):
        raise DataValidationError(
            f"Line {source_line}, {column}: expected a list, got {type(parsed).__name__}"
        )
    return list(parsed)


def normalized_text_item(value: object, column: str, source_line: int) -> str:
    if not isinstance(value, str):
        raise DataValidationError(
            f"Line {source_line}, {column}: expected text, got {value!r}"
        )
    cleaned = value.strip()
    if not cleaned:
        raise DataValidationError(f"Line {source_line}, {column}: empty list item")
    return cleaned


def normalized_vintage(value: object, column: str, source_line: int) -> str:
    if isinstance(value, bool):
        raise DataValidationError(
            f"Line {source_line}, {column}: invalid vintage {value!r}"
        )
    if isinstance(value, int):
        cleaned = str(value)
    elif isinstance(value, str):
        cleaned = value.strip()
    else:
        raise DataValidationError(
            f"Line {source_line}, {column}: invalid vintage {value!r}"
        )

    if cleaned == "N.V.":
        return cleaned
    if len(cleaned) == 4 and cleaned.isdigit():
        return cleaned
    raise DataValidationError(
        f"Line {source_line}, {column}: expected a four-digit year or 'N.V.', got {value!r}"
    )


def explode_list(
    frame: pd.DataFrame,
    source_column: str,
    value_column: str,
    normalizer: Callable[[object, str, int], str],
) -> pd.DataFrame:
    """Return unique (WineID, item) rows from a list-valued source column."""
    records: list[tuple[int, str]] = []
    for offset, row in enumerate(
        frame[["WineID", source_column]].itertuples(index=False, name=None),
        start=2,
    ):
        wine_id, raw_value = row
        parsed = parse_list_cell(raw_value, source_column, offset)
        for item in parsed:
            records.append(
                (int(wine_id), normalizer(item, source_column, offset))
            )

    result = pd.DataFrame(records, columns=["WineID", value_column])
    return result.drop_duplicates(ignore_index=True)


def normalize(frame: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Map the wide source table to the nine relational tables."""
    validate_dependency(frame, "Code", ["Country"])
    validate_dependency(frame, "RegionID", ["Code", "RegionName"])
    validate_dependency(frame, "WineryID", ["Website", "WineryName"])

    countries = (
        frame[["Code", "Country"]]
        .drop_duplicates(subset=["Code"])
        .sort_values("Code", ignore_index=True)
    )
    regions = (
        frame[["RegionID", "Code", "RegionName"]]
        .drop_duplicates(subset=["RegionID"])
        .sort_values("RegionID", ignore_index=True)
    )
    wineries = (
        frame[["WineryID", "Website", "WineryName"]]
        .drop_duplicates(subset=["WineryID"])
        .sort_values("WineryID", ignore_index=True)
    )
    wineries["Website"] = wineries["Website"].replace("", pd.NA)

    wines = frame[TABLE_COLUMNS["WINE"]].sort_values(
        "WineID", ignore_index=True
    )

    wine_grape = explode_list(
        frame, "Grapes", "Grapes", normalized_text_item
    ).sort_values(["WineID", "Grapes"], ignore_index=True)
    grapes = (
        wine_grape[["Grapes"]]
        .drop_duplicates()
        .sort_values("Grapes", ignore_index=True)
    )

    wine_harmonization = explode_list(
        frame, "Harmonize", "Harmonize", normalized_text_item
    ).sort_values(["WineID", "Harmonize"], ignore_index=True)
    harmonizations = (
        wine_harmonization[["Harmonize"]]
        .rename(columns={"Harmonize": "Harmonizes"})
        .drop_duplicates()
        .sort_values("Harmonizes", ignore_index=True)
    )

    vintages = explode_list(
        frame, "Vintages", "Vintages", normalized_vintage
    ).sort_values(["WineID", "Vintages"], ignore_index=True)

    return {
        "COUNTRY": countries,
        "REGION": regions,
        "WINERY": wineries,
        "WINE": wines,
        "GRAPE": grapes,
        "HARMONIZATION": harmonizations,
        "VINTAGE": vintages,
        "WINE-GRAPE": wine_grape,
        "WINE-HARMONIZATION": wine_harmonization,
    }


def write_csvs(tables: dict[str, pd.DataFrame], folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for table_name, columns in TABLE_COLUMNS.items():
        output_path = folder / f"{table_name}.csv"
        with output_path.open("w", encoding="utf-8", newline="") as stream:
            tables[table_name][columns].to_csv(stream, index=False)


def create_database(
    tables: dict[str, pd.DataFrame], schema_path: Path, database_path: Path
) -> dict[str, int]:
    """Build and validate a temporary database, then replace the output."""
    database_path.parent.mkdir(parents=True, exist_ok=True)
    file_descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{database_path.name}.", suffix=".tmp", dir=database_path.parent
    )
    os.close(file_descriptor)
    temporary_path = Path(temporary_name)

    try:
        connection = sqlite3.connect(temporary_path)
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.executescript(schema_path.read_text(encoding="utf-8"))

            for table_name, columns in TABLE_COLUMNS.items():
                tables[table_name][columns].to_sql(
                    table_name,
                    connection,
                    if_exists="append",
                    index=False,
                    method="multi",
                    chunksize=100,
                )
            connection.commit()

            counts = {
                table_name: connection.execute(
                    f'SELECT COUNT(*) FROM "{table_name}"'
                ).fetchone()[0]
                for table_name in TABLE_COLUMNS
            }
            expected = {
                table_name: len(table) for table_name, table in tables.items()
            }
            if counts != expected:
                raise RuntimeError(
                    f"Database row counts do not match cleaned tables: {counts} != {expected}"
                )

            foreign_key_errors = connection.execute(
                "PRAGMA foreign_key_check"
            ).fetchall()
            if foreign_key_errors:
                raise RuntimeError(
                    f"Foreign-key errors found: {foreign_key_errors[:5]}"
                )

            integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                raise RuntimeError(f"SQLite integrity check failed: {integrity}")
        finally:
            connection.close()

        os.replace(temporary_path, database_path)
        return counts
    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        default=BASE_DIR / "4-XWines/X-Wines.tsv",
    )
    parser.add_argument(
        "database", nargs="?", type=Path, default=BASE_DIR / "Wines.db"
    )
    parser.add_argument(
        "schema", nargs="?", type=Path, default=BASE_DIR / "schema.sql"
    )
    parser.add_argument(
        "csv_directory", nargs="?", type=Path, default=BASE_DIR / "csv"
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        source = read_source(args.input)
        tables = normalize(source)
        write_csvs(tables, args.csv_directory)
        counts = create_database(tables, args.schema, args.database)
    except (OSError, ValueError, sqlite3.Error, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Read {len(source)} wines from {args.input}")
    print(f"Wrote cleaned CSV files to {args.csv_directory}/")
    print(f"Built and validated {args.database}")
    for table_name, count in counts.items():
        print(f"  {table_name:<22}{count:>7}")
    print("Checks OK: row counts, integrity and foreign keys are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
