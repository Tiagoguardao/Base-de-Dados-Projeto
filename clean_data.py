#!/usr/bin/env python3
"""Clean the X-Wines data, write one CSV file per table and build the Wines.db database.

Input: the wines table as one CSV file (one row per wine, columns WineID, WineName, Type,
Elaborate, Grapes, Harmonize, ABV, Body, Acidity, Code, Country, RegionID, RegionName,
WineryID, WineryName, Website, Vintages).

Steps:
  1. Clean: split the list columns and separate the data into one table per entity.
  2. Write one CSV file per table in the csv folder (COUNTRY.csv, REGION.csv, WINE.csv, ...).
  3. Create the database from schema.sql and import those CSV files.
  4. Check the result (row counts, no list items lost, foreign keys).

Cleaning done:
  * Grapes, Harmonize and Vintages hold lists written as text, e.g. "['Pork', 'Beef']" or
    "[2020, 2019, 'N.V.']". Each list is split so every item becomes its own row in a link
    table (WINE_GRAPE, WINE_HARMONIZATION, VINTAGE).
  * Vintage 'N.V.' (non-vintage, no year) is dropped, because VINTAGE.Vintages is a number.
  * Repeated items inside one list are stored once.
  * Text is trimmed; an empty Website is left empty and becomes NULL in the database.
  * Country, region and winery data repeated on every wine row is stored once each.

Usage:
    python3 clean_data.py [input.csv] [output.db] [schema.sql] [csv_folder]
Defaults: X-Wines.csv  Wines.db  schema.sql  csv   (an existing output file is replaced)
"""
import ast
import csv
import os
import sqlite3
import sys

REQUIRED = ["WineID", "WineName", "Type", "Elaborate", "Grapes", "Harmonize", "ABV",
            "Body", "Acidity", "Code", "Country", "RegionID", "RegionName",
            "WineryID", "WineryName", "Website", "Vintages"]

# table -> columns, in the order they are created in schema.sql (parents first)
TABLES = {
    "COUNTRY": ["Code", "Country"],
    "REGION": ["RegionID", "Code", "RegionName"],
    "WINERY": ["Winery", "Website", "WineryName"],
    "WINE": ["WineID", "RegionID", "WineryID", "ABV", "Body", "Type", "Elaborate",
             "WineName", "Acidity"],
    "GRAPE": ["Grapes"],
    "HARMONIZATION": ["Harmonizes"],
    "VINTAGE": ["WineID", "Vintages"],
    "WINE_GRAPE": ["WineID", "Grapes"],
    "WINE_HARMONIZATION": ["WineID", "Harmonizes"],
}


def text(value):
    """Trimmed text ('' when the cell is empty)."""
    return (value or "").strip()


def parse_list(value):
    """Turn "['a', 'b']" or "[2020, 'N.V.']" into a Python list ([] if empty)."""
    value = text(value)
    if not value:
        return []
    try:
        items = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        raise ValueError(f"cannot read list: {value[:60]!r}")
    if not isinstance(items, (list, tuple)):
        items = [items]
    return list(items)


def unique(items):
    """Keep the first occurrence of each item, in order."""
    seen, out = set(), []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def load_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"Missing columns in {path}: {', '.join(missing)}")
        return list(reader)


def clean(rows):
    """Step 1: turn the wide table into one list of rows per table.

    Returns (tables, items) where items counts the list items found in the source,
    used later to check that nothing was lost."""
    countries, regions, wineries = {}, {}, {}
    out = {name: [] for name in TABLES}
    grapes, dishes = set(), set()
    items = {"grapes": 0, "dishes": 0, "years": 0, "nv": 0}

    for n, r in enumerate(rows, start=2):  # line 1 of the file is the header
        try:
            wine_id = int(r["WineID"])
            region_id = int(r["RegionID"])
            winery_id = int(r["WineryID"])
            grape_list = unique(str(g).strip() for g in parse_list(r["Grapes"]) if str(g).strip())
            dish_list = unique(str(d).strip() for d in parse_list(r["Harmonize"]) if str(d).strip())
            year_list = unique(parse_list(r["Vintages"]))
        except ValueError as e:
            sys.exit(f"Line {n}: {e}")

        countries[text(r["Code"])] = text(r["Country"])
        regions[region_id] = (text(r["Code"]), text(r["RegionName"]))
        wineries[winery_id] = (text(r["Website"]), text(r["WineryName"]))
        out["WINE"].append([wine_id, region_id, winery_id, text(r["ABV"]), text(r["Body"]),
                            text(r["Type"]), text(r["Elaborate"]), text(r["WineName"]),
                            text(r["Acidity"])])

        for g in grape_list:
            grapes.add(g)
            out["WINE_GRAPE"].append([wine_id, g])
        for d in dish_list:
            dishes.add(d)
            out["WINE_HARMONIZATION"].append([wine_id, d])
        for y in year_list:
            try:
                out["VINTAGE"].append([wine_id, int(y)])
            except (ValueError, TypeError):
                items["nv"] += 1  # 'N.V.' = non-vintage, no year to store
        items["grapes"] += len(grape_list)
        items["dishes"] += len(dish_list)
        items["years"] += len(year_list)

    out["COUNTRY"] = [[c, name] for c, name in sorted(countries.items())]
    out["REGION"] = [[i, c, name] for i, (c, name) in sorted(regions.items())]
    out["WINERY"] = [[i, site, name] for i, (site, name) in sorted(wineries.items())]
    out["GRAPE"] = [[g] for g in sorted(grapes)]
    out["HARMONIZATION"] = [[d] for d in sorted(dishes)]
    return out, items


def write_csvs(tables, folder):
    """Step 2: one CSV file per table."""
    os.makedirs(folder, exist_ok=True)
    for name, columns in TABLES.items():
        with open(os.path.join(folder, name + ".csv"), "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(tables[name])


def import_csvs(conn, folder):
    """Step 3: fill each table from its CSV file (an empty cell becomes NULL)."""
    for name, columns in TABLES.items():
        with open(os.path.join(folder, name + ".csv"), newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)  # header
            data = [[cell if cell != "" else None for cell in row] for row in reader]
        marks = ", ".join("?" * len(columns))
        conn.executemany(f"INSERT INTO {name} ({', '.join(columns)}) VALUES ({marks})", data)


def check(conn, tables, items, n_wines):
    """Step 4: make sure the database matches what was cleaned."""
    problems = []
    for name in TABLES:
        in_db = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        if in_db != len(tables[name]):
            problems.append(f"{name}: {in_db} rows in the database, {len(tables[name])} in the CSV")
    if len(tables["WINE"]) != n_wines:
        problems.append(f"WINE has {len(tables['WINE'])} rows, the source has {n_wines}")
    # no list item lost: every item of every list became a row (except the N.V. years)
    if len(tables["WINE_GRAPE"]) != items["grapes"]:
        problems.append("some grapes were lost")
    if len(tables["WINE_HARMONIZATION"]) != items["dishes"]:
        problems.append("some dishes were lost")
    if len(tables["VINTAGE"]) + items["nv"] != items["years"]:
        problems.append("some vintage years were lost")
    if conn.execute("PRAGMA foreign_key_check").fetchall():
        problems.append("foreign key check found rows that point to nothing")
    return problems


def main():
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "X-Wines.csv"
    db_path = sys.argv[2] if len(sys.argv) > 2 else "Wines.db"
    schema_path = sys.argv[3] if len(sys.argv) > 3 else "schema.sql"
    folder = sys.argv[4] if len(sys.argv) > 4 else "csv"

    rows = load_rows(csv_path)
    tables, items = clean(rows)
    write_csvs(tables, folder)

    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    try:
        with open(schema_path, encoding="utf-8") as f:
            conn.executescript(f.read())
        import_csvs(conn, folder)
        conn.commit()
        problems = check(conn, tables, items, len(rows))

        print(f"Read {len(rows)} wines from {csv_path}")
        print(f"Wrote one CSV per table in {folder}/ and built {db_path}")
        for name in TABLES:
            print(f"  {name:<20}{conn.execute(f'SELECT COUNT(*) FROM {name}').fetchone()[0]:>7}")
        print(f"Skipped {items['nv']} 'N.V.' vintage entries (no year).")
        if problems:
            print("PROBLEMS:")
            for p in problems:
                print("  -", p)
            sys.exit(1)
        print("Checks OK: no list items lost, foreign keys fine.")
    except sqlite3.IntegrityError as e:
        conn.close()
        os.remove(db_path)
        sys.exit(f"Data does not fit the schema: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
