-- No standalone redemption JSON file was supplied. When the partner feed is available,
-- upload one JSON object per file (or one JSON object per line) to the stage folder below.
-- This is a bulk Snowflake COPY, not a Python row-by-row insert.
COPY INTO SKYPOINTS_DB.RAW.REDEMPTION_LANDING (SOURCE_FILE, PAYLOAD)
FROM (
  SELECT METADATA$FILENAME, $1
  FROM @SKYPOINTS_DB.RAW.INGEST_STAGE/redemptions/
  (FILE_FORMAT => SKYPOINTS_DB.RAW.JSON_FF)
)
ON_ERROR = CONTINUE;
