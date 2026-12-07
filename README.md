# SkyPoints — Incubyte Data Engineering Assessment

A Snowflake-first, batch-oriented reference implementation for the SkyPoints member-profile and partner-redemption assessment.

## Scope and source-data boundaries

Supplied assessment inputs:
- `data/source/IND(in).csv`
- `data/source/USA(in).csv`
- `data/source/AUS(Sheet1).csv`
- `docs/DE_Assessment_file.pdf`

The assessment PDF also describes a pipe-delimited H/D member feed and a JSON redemption feed, but those separate feed files were **not supplied**. This repository therefore:
1. ingests the three supplied country extracts;
2. implements an H/D parser against the layouts shown in the PDF;
3. implements JSON redemption flattening against the JSON structure shown in the PDF;
4. includes clearly labelled synthetic fixtures for testing H/D, redemption, and cross-country movement;
5. does not claim that synthetic fixtures are production source data.


## Architecture
```text
Three supplied CSV extracts ──> Snowflake RAW.MEMBER_LANDING
                                  │
PDF-defined H/D feed ────────────┤  (parser + staged H/D output)
                                  ▼
                            STAGING.MEMBER
                                  │
                    validation / quarantine
                                  │
                     latest record per member
                                  │
                  TARGET.MEMBER_BY_COUNTRY
                                  │
             ┌────────────────────┼────────────────────┐
             │                    │                    │
        MEMBER_IND_TARGET   MEMBER_USA_TARGET   MEMBER_AUS_TARGET
             │                    │                    │
        MEMBER_PHIL_TARGET  MEMBER_CAN_TARGET
       
PDF-defined partner JSON ──> RAW.REDEMPTION_LANDING
                                  │
                            STAGING.REDEMPTION
                                  │
                  TARGET.REDEMPTION_TRANSACTION
                                  │
                       join to member profile
```

The canonical `TARGET.MEMBER_BY_COUNTRY` table maintains the latest valid member record and current country assignment. Five physical country-specific target tables are refreshed from this canonical table.
```

### Important modelling decisions and assumptions

- **Country extract identifiers:** The sample CSVs reuse IDs `1`, `2`, and `3` across different countries and contain different names. Treating those values as globally unique would incorrectly merge unrelated people. For CSV extracts, the pipeline creates `member_key = SOURCE_COUNTRY || ':' || SOURCE_MEMBER_ID`. The H/D feed's `Member_Id` is treated as the global member identifier (`member_key = Member_Id`) because that feed is the global profile feed described by the assessment.
- **Migration:** A real cross-country move can only be established when the same stable global `Member_Id` appears in records with different countries and a reliable ordering timestamp. The supplied CSV extracts do not demonstrate this. A synthetic test fixture verifies the migration rule without misrepresenting source data.
- **Latest-record ordering:** The assessment says “latest record wins” but does not define a source update timestamp. The SQL uses `record_effective_ts` when supplied; otherwise it falls back to `last_flight_date`, then `enrollment_date`, then ingestion timestamp. This fallback is explicitly an assumption and should be confirmed with the source owner. A stable source sequence is used as a final tie-breaker when available.
- **Key-column discrepancy:** The PDF marks `Member Name` as a key column while also supplying `Member ID`. Names are not reliable identifiers. The implementation enforces non-null `Member_Name` as specified and uses `Member_Id` as the logical member identity for deduplication and joins. This is documented rather than silently changing the specification.
- **H/D layout discrepancy:** The PDF field table lists Post Code, but its sample header/detail layout omits it. The parser supports both 10-field (no post code) and 11-field (with post code) layouts.
- **Country targets:** A single canonical `TARGET.MEMBER_BY_COUNTRY` table is the scalable source of truth. Country-specific views are created for the supplied extracts and the countries shown in the PDF examples. New country views can be added without duplicating pipeline logic.
- **Date handling:** CSV date parsing is source-specific. Invalid or ambiguous values are quarantined, not silently coerced. USA compact dates are interpreted as `M[M]D[D]YYYY`; India slash dates as `M/D/YYYY`; Australia dates as ISO `YYYY-MM-DD`.
- **Age:** Calculated as of the run date using exact birthday-aware logic. Null DOB yields null age.
- **Stale member:** `TRUE` only when `DATEDIFF('day', last_flight_date, CURRENT_DATE()) > 90`. A missing flight date yields null, not a false assertion.
- **Redemptions:** Each item in `redemptions[]` becomes one transaction row. The join uses `member_id` and preserves transactions even when a profile is not yet found (left join).

## Repository layout

```text
sql/
  00_setup.sql
  01_load_supplied_csvs.sql
  01b_load_hd_feed.sql
  01c_load_redemptions.sql
  02_stage_and_validate.sql
  03_member_targets.sql
  04_redemptions.sql
  05_quality_checks.sql
  06_integration_test.sql
src/sky_points/
  __init__.py
  dates.py
  hd_parser.py
  csv_normalizer.py
  json_redemptions.py
  cli.py
tests/
  test_dates.py
  test_hd_parser.py
  test_csv_normalizer.py
  test_json_redemptions.py
  test_latest_record.py
data/source/                 # supplied files
data/fixtures/               # synthetic test-only feeds
docs/                        # assessment PDF and design notes
```

## Requirements

- Python 3.10+
- Snowflake account with permission to create database/schema, stage, file format, tables, views and execute SQL.
- SnowSQL or Snowflake Web UI worksheet for SQL scripts.
- Python dependencies in `requirements.txt`.

## Setup

1. Create and activate a Python 3.10+ virtual environment.
2. Install local test dependencies:

   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\\Scripts\\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Open a Snowflake worksheet in a role with database, schema, stage, table, view and COPY privileges.
4. Run `sql/00_setup.sql`.
5. Upload the supplied CSVs to `@SKYPOINTS_DB.RAW.INGEST_STAGE` using these simple stage object names:
   - `ind.csv` (original: `IND(in).csv`)
   - `usa.csv` (original: `USA(in).csv`)
   - `aus.csv` (original: `AUS(Sheet1).csv`)
6. Run `sql/01_load_supplied_csvs.sql`.

7. Process the supplied H/D assessment fixture:

   ```bash
   python -m sky_points.cli hd-to-jsonl --file data/fixtures/hd_sample.txt --output build/hd_members.jsonl
   ```

   Upload `build/hd_members.jsonl` to `@SKYPOINTS_DB.RAW.INGEST_STAGE/hd/`, then run `sql/01b_load_hd_feed.sql`.

8. Load the supplied redemption assessment fixture:

   Upload `data/fixtures/redemptions_sample.json` to `@SKYPOINTS_DB.RAW.INGEST_STAGE/redemptions/`, then run `sql/01c_load_redemptions.sql`.

9. Run the following SQL scripts in order:
   - `sql/02_stage_and_validate.sql`
   - `sql/03_member_targets.sql`
   - `sql/04_redemptions.sql`
   - `sql/05_quality_checks.sql`

10. Run `sql/06_integration_test.sql`. Expected result: zero failing rows.

11. Run local tests:
   ```bash
   PYTHONPATH=src pytest -q
   ```

The current source package can be run directly with `PYTHONPATH=src`; editable installation is optional. Snowflake SQL is executed in Snowflake, not against a local substitute.

## Loading at scale

The SQL path uses staged bulk `COPY INTO` and set-based SQL transformations rather than Python row-by-row inserts. In production, use Snowpipe or scheduled `COPY INTO` for continuous/batch ingestion, file-load history for replay protection, warehouse sizing appropriate to volume, and incremental `MERGE` operations. For billions of records/day, partition workloads by ingestion date/source, use appropriately sized warehouses and micro-batches, monitor COPY/transform history, and evaluate clustering only from query-profile evidence. Do not assume a single warehouse or one giant transaction is appropriate.

The local Python utilities are for deterministic parsing, source normalisation and tests; they are not the high-volume transport mechanism. The H/D converter writes JSONL so Snowflake can bulk-load parsed rows with `COPY INTO`.

## Data quality and operational behaviour

- Raw source values are retained as strings / VARIANT before typed conversion.
- Failed type conversions and mandatory-field failures are written to `QUARANTINE.MEMBER_REJECTS` with source filename, source row number, raw payload and reason.
- Duplicate and migration checks are explicit.
- The target is refreshed with `MERGE` semantics and the latest global record wins.
- SQL scripts are designed to be rerunnable. File-load history and stable business keys prevent duplicate target insertion; verify stage filenames and file contents before reloading changed files.

## Git workflow

Use meaningful commits after each completed milestone. Suggested sequence:

```bash
git init
git add README.md docs data/source requirements.txt
git commit -m "Add assessment inputs and document source assumptions"
git add src
git commit -m "Implement source normalisation and H-D JSON parsers"
git add sql/00_setup.sql sql/01_load_supplied_csvs.sql
git commit -m "Add Snowflake raw landing and bulk ingestion"
git add sql/02_stage_and_validate.sql sql/03_member_targets.sql
git commit -m "Implement typed staging validation and latest-member targets"
git add sql/04_redemptions.sql sql/05_quality_checks.sql
git commit -m "Implement redemption flattening and data quality checks"
git add tests sql/06_integration_test.sql
git commit -m "Add parser unit tests and Snowflake integration checks"
git add .
git commit -m "Finalize setup documentation and assessment runbook"
```

Only make commits for work actually completed. Do not manufacture timestamps, authorship, or a misleading history. Push the repository to a public GitHub/GitLab repository only after reviewing the contents and confirming no secrets or personal data are present.

## Known limitations to disclose in the live demo

- The actual H/D daily feed and actual partner JSON file were not provided; those paths are implemented against the PDF examples and synthetic test fixtures.
- The assessment does not define an authoritative update timestamp. The fallback ordering is documented and must be confirmed.
- The CSV extracts do not contain a shared global identifier; country-qualified keys are used to avoid false cross-country merges.

### Country-Specific Target Tables

The canonical table `TARGET.MEMBER_BY_COUNTRY` maintains
the latest valid member record and current country assignment.

Five physical country-specific target tables are maintained:

- MEMBER_IND_TARGET
- MEMBER_USA_TARGET
- MEMBER_AUS_TARGET
- MEMBER_PHIL_TARGET
- MEMBER_CAN_TARGET

Each table is refreshed from the canonical target after
the latest-member selection and country-routing process.

This architecture separates canonical member identity
management from country-specific downstream consumption.