# AGENTS.md

## Project overview

This repository contains a database-course project based on the X-Wines
dataset. The source is a tab-separated file that is normalized into nine
relational tables, exported as CSV files, and loaded into SQLite.

The canonical data pipeline is **`data/build_database.py`**. It uses pandas and
reads the source explicitly as TSV with `sep="\t"`.

The current relational schema is defined in `data/schema.sql`, and the generated
database is `data/Wines.db`.

## Current project state

Snapshot verified on 2026-12-05:

- `data/Wines.db` passes `PRAGMA integrity_check`.
- `PRAGMA foreign_key_check` returns no rows.
- Current table counts:
  - `COUNTRY`: 31
  - `REGION`: 324
  - `WINERY`: 792
  - `WINE`: 1007
  - `GRAPE`: 188
  - `HARMONIZATION`: 46
  - `VINTAGE`: 30251
  - `"WINE-GRAPE"`: 1584
  - `"WINE-HARMONIZATION"`: 4199

Generated artifacts currently include `data/Wines.db` and the `data/csv/` directory.
Treat these as build outputs unless a task explicitly requires committing them.

## Authoritative files

- `data/build_database.py`: canonical pandas-based TSV cleaning and database build.
- `data/schema.sql`: authoritative SQLite relational schema.
- `data/4-XWines/X-Wines.tsv`: source dataset used by the pipeline.
- `data/4-XWines/X-Wines.xlsx`: original spreadsheet version of the dataset.
- `data/requirements.txt`: Python dependency declaration; currently pandas 2.x.
- `data/Wines.db`: generated SQLite database.
- `data/csv/`: generated normalized CSV files, one per relational table.
- `queries/perguntas.md`: ten SQL exercises in increasing difficulty.
- `queries/queries.sql`: Diogo's ten SQL queries, used by the app (with the key
  columns for links added) and by section 2.2.
- `queries/consultas.sql`: other SQL for the same questions, used by Diogo only
  to check his results. Do not use it in the app, report or slides.
- `Modelos/Wines- modelo relacional.jpg.png`: original diagram used as the
  visual reference.
- `Modelos/X-Wines-modelo-relacional.svg`: corrected, editable relational
  diagram.
- `Modelos/X-Wines-modelo-relacional.png`: rendered corrected diagram.
- `Bases de Dados.pdf`: assignment specification.
- `app/`: final Flask application: Diogo's site with the VINTAGE pages and the
  links in the query results added. It reads `data/Wines.db`,
  `queries/queries.sql` and `queries/perguntas.json`.
- `historico/site-diogo/`: Diogo's site as it was on 5 December 2026 (reference).

Preserve all original datasets, notebooks, PDFs, and reference images. Do not
edit or overwrite them unless the user explicitly requests it.

## Legacy script warning

`data/clean_data.py` is a legacy implementation and is **not** the canonical
pipeline.

Known problems in that file:

- It uses `csv.DictReader` with the default comma delimiter, so it does not
  correctly read `data/4-XWines/X-Wines.tsv`.
- Its default input is the nonexistent root-level `X-Wines.csv`.
- Its `TABLES` mapping uses legacy link table names and legacy identifiers
  for the winery key and the harmonization link column.
- It discards `N.V.` values, whereas the current schema deliberately stores
  `N.V.` as a valid vintage.

Do not use `data/clean_data.py` to rebuild `data/Wines.db` unless it is first brought
into full agreement with `data/build_database.py` and `data/schema.sql`.

## Relational schema

The database contains these tables and relationships:

- `COUNTRY(Code PK NOT NULL, Country)`
- `REGION(RegionID PK, Code FK -> COUNTRY.Code, RegionName)`
- `WINERY(WineryID PK, Website NULL, WineryName)`
- `WINE(WineID PK, RegionID FK -> REGION.RegionID, WineryID FK ->
  WINERY.WineryID, ABV, Body, Type, Elaborate, WineName, Acidity)`
- `GRAPE(Grapes PK NOT NULL)`
- `HARMONIZATION(Harmonizes PK NOT NULL)`
- `VINTAGE(WineID PK/FK -> WINE.WineID, Vintages PK)`
- `"WINE-GRAPE"(WineID PK/FK -> WINE.WineID, Grapes PK/FK -> GRAPE.Grapes)`
- `"WINE-HARMONIZATION"(WineID PK/FK -> WINE.WineID, Harmonize PK/FK ->
  HARMONIZATION.Harmonizes)`

The link tables implement the many-to-many relationships; SQL must quote
`"WINE-GRAPE"` and `"WINE-HARMONIZATION"` with double quotes. `Website` is
nullable. `ABV` is constrained to 0 through 100. `Vintages` is text because
the source domain contains four-digit years and the special value `N.V.`.

Indexes exist for foreign-key and commonly searched columns. Foreign-key
cascades are defined from `VINTAGE`, `"WINE-GRAPE"`, and
`"WINE-HARMONIZATION"` to `WINE`.

## Data cleaning and normalization rules

`data/build_database.py` performs the following:

1. Reads `data/4-XWines/X-Wines.tsv` with pandas using an explicit tab separator,
   UTF-8 BOM handling, and string-preserving options.
2. Verifies all required source columns and mandatory values.
3. Converts `WineID`, `RegionID`, and `WineryID` to integers.
4. Converts `ABV` to a float and validates the 0–100 range.
5. Rejects duplicate `WineID` values.
6. Validates the functional dependencies for countries, regions, and wineries.
7. Parses the list-valued `Grapes`, `Harmonize`, and `Vintages` fields
   safely with `ast.literal_eval`.
8. Trims text and rejects malformed or empty list elements.
9. Deduplicates normalized relationship rows.
10. Preserves valid four-digit vintages and `N.V.`.
11. Converts an empty winery website to SQL `NULL`.
12. Exports one UTF-8 CSV per table.
13. Builds a temporary SQLite database from `data/schema.sql`, populates tables
    from the cleaned dataframes in parent-before-child order, validates counts
    and foreign keys, and only then replaces the requested output database.

Keep table identifiers and CSV column names synchronized across
`data/schema.sql`, `TABLE_COLUMNS`, export order, import order, validation, SQL
queries, and the relational diagram.

## Running the canonical pipeline

Install dependencies:

```bash
python3 -m pip install -r data/requirements.txt
```

Run with the defaults:

```bash
python3 data/build_database.py
```

The defaults are:

```text
input:       data/4-XWines/X-Wines.tsv
database:    data/Wines.db
schema:      data/schema.sql
CSV folder:  data/csv
```

The script also accepts explicit positional paths:

```bash
python3 data/build_database.py <input.tsv> <output.db> <schema.sql> <csv_directory>
```

## Validation after data or schema changes

After changing cleaning logic or the schema:

1. Run `python3 -m py_compile data/build_database.py`.
2. Run the complete pipeline on `data/4-XWines/X-Wines.tsv`.
3. Confirm the script completes without validation errors.
4. Run `PRAGMA integrity_check`; it must return `ok`.
5. Run `PRAGMA foreign_key_check`; it must return no rows.
6. Compare every database row count with the normalized dataframe and CSV.
7. Inspect representative country, region, winery, wine, grape,
   harmonization, and vintage rows.
8. Check list expansion, duplicates, empty websites, four-digit vintages, and
   `N.V.` explicitly.

Useful read-only checks:

```bash
sqlite3 data/Wines.db "PRAGMA integrity_check;"
sqlite3 data/Wines.db "PRAGMA foreign_key_check;"
sqlite3 data/Wines.db ".schema"
```

## Relational diagram conventions

The corrected diagram must remain visually identical in style to
`Modelos/Wines- modelo relacional.jpg.png`:

- 1426 × 647 canvas
- black background
- thin white table borders and connectors
- compact white text
- original table placement
- arrows directed from foreign keys to referenced primary keys
- no cardinality labels, title, legend, types, or decorative redesign

Only the database identifiers are corrected in the new diagram. The current
files are:

- editable source: `Modelos/X-Wines-modelo-relacional.svg`
- rendered image: `Modelos/X-Wines-modelo-relacional.png`

The diagram identifiers include `WINE-GRAPE`, `WINE-HARMONIZATION`, `Grapes`,
`Harmonize`, `Harmonizes`, and `Vintages`, matching `data/schema.sql`.

If the schema changes, update both diagram files and verify the PNG visually.

## SQL exercise work

`queries/perguntas.md` contains ten questions ordered by increasing
difficulty. `queries/queries.sql` contains Diogo's solutions.

The exercises cover:

- selection, filtering, and ordering
- explicit joins
- many-to-many relationships
- `COUNT`, `AVG`, `ROUND`, `GROUP BY`, and `HAVING`
- absence with `NOT EXISTS`
- comparison against an aggregate average
- simultaneous membership in several harmonizations
- exact equality of grape and harmonization sets
- elimination of symmetric wine pairs with `WineID < WineID`

For SQLite queries:

- Prefer explicit `JOIN ... ON ...` syntax.
- Use single quotes for string literals.
- Use `COUNT(*)` or `COUNT(DISTINCT ...)` for quantities; never
  `SUM(WineID)`.
- Do not rely on a `SELECT` alias in `HAVING` when the aggregate expression
  can be written directly.
- Use `NOT EXISTS` when `NULL` behavior could make `NOT IN` unsafe.
- Remember that a composite primary key already prevents duplicate pairs, so
  `DISTINCT` is not always necessary.

The database can be opened in DataGrip by creating a SQLite data source and
selecting `data/Wines.db`. Queries can be run from a query console.

## Change discipline

- Make small, scoped edits.
- Preserve source files and reference material.
- Do not rewrite unrelated notebook or application files.
- Maintain UTF-8 encoding and safe CSV newline handling.
- Populate parent tables before child/link tables.
- Keep foreign keys enabled and preserve referential integrity.
- Document behavior for missing, duplicate, malformed, and non-vintage data.
- Avoid committing `.DS_Store`, notebook checkpoints, virtual environments,
  temporary databases, or other machine-specific artifacts.
- Report assumptions about ambiguous source data in the final handoff.
