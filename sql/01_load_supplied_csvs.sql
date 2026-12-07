
-- ============================================================
-- STEP 01: LOAD THE THREE SUPPLIED CSV FILES INTO RAW
-- Database: SKYPOINTS_DB
-- Warehouse: SKYPOINTS_WH
-- ============================================================

USE WAREHOUSE SKYPOINTS_WH;
USE DATABASE SKYPOINTS_DB;
USE SCHEMA RAW;

-- INDIA: ID, Name, DOB, TierCode, EnrollmentDate,
--        Individual or Corporate, Flight Date

COPY INTO SKYPOINTS_DB.RAW.MEMBER_LANDING
(
    SOURCE_COUNTRY, SOURCE_FILE, SOURCE_ROW_NUMBER,
    SOURCE_MEMBER_ID, MEMBER_NAME, DOB_RAW, TIER_CODE,
    ENROLLMENT_DATE_RAW, LAST_FLIGHT_DATE_RAW, MEMBER_TYPE,
    AGENT_NAME, STATE, COUNTRY_RAW, POST_CODE_RAW,
    IS_ACTIVE, RAW_PAYLOAD
)
FROM
(
    SELECT
        'IND',
        'IND(in).csv',
        METADATA$FILE_ROW_NUMBER,
        $1, $2, $3, $4, $5, $7, $6,
        NULL, NULL, 'IND', NULL, NULL,
        OBJECT_CONSTRUCT_KEEP_NULL(
            'ID', $1,
            'Name', $2,
            'DOB', $3,
            'TierCode', $4,
            'EnrollmentDate', $5,
            'Individual or Corporate', $6,
            'Flight Date', $7
        )
    FROM @SKYPOINTS_DB.RAW.INGEST_STAGE
    (
        FILE_FORMAT => SKYPOINTS_DB.RAW.CSV_COMMA_FF,
        PATTERN => '.*IND.*[.]csv'
    )
)
ON_ERROR = CONTINUE;


-- USA: ID, Name, TierCode, EnrollmentDate, FlightDate
-- DOB is not provided in this source.

COPY INTO SKYPOINTS_DB.RAW.MEMBER_LANDING
(
    SOURCE_COUNTRY, SOURCE_FILE, SOURCE_ROW_NUMBER,
    SOURCE_MEMBER_ID, MEMBER_NAME, DOB_RAW, TIER_CODE,
    ENROLLMENT_DATE_RAW, LAST_FLIGHT_DATE_RAW, MEMBER_TYPE,
    AGENT_NAME, STATE, COUNTRY_RAW, POST_CODE_RAW,
    IS_ACTIVE, RAW_PAYLOAD
)
FROM
(
    SELECT
        'USA',
        'USA(in).csv',
        METADATA$FILE_ROW_NUMBER,
        $1, $2, NULL, $3, $4, $5,
        NULL, NULL, NULL, 'USA', NULL, NULL,
        OBJECT_CONSTRUCT_KEEP_NULL(
            'ID', $1,
            'Name', $2,
            'TierCode', $3,
            'EnrollmentDate', $4,
            'FlightDate', $5
        )
    FROM @SKYPOINTS_DB.RAW.INGEST_STAGE
    (
        FILE_FORMAT => SKYPOINTS_DB.RAW.CSV_COMMA_FF,
        PATTERN => '.*USA.*[.]csv'
    )
)
ON_ERROR = CONTINUE;


-- AUSTRALIA: Unique ID, Member Name, Tier Type,
--            Date of Birth, Date of Enrollment, Date of Flight

COPY INTO SKYPOINTS_DB.RAW.MEMBER_LANDING
(
    SOURCE_COUNTRY, SOURCE_FILE, SOURCE_ROW_NUMBER,
    SOURCE_MEMBER_ID, MEMBER_NAME, DOB_RAW, TIER_CODE,
    ENROLLMENT_DATE_RAW, LAST_FLIGHT_DATE_RAW, MEMBER_TYPE,
    AGENT_NAME, STATE, COUNTRY_RAW, POST_CODE_RAW,
    IS_ACTIVE, RAW_PAYLOAD
)
FROM
(
    SELECT
        'AUS',
        'AUS(Sheet1).csv',
        METADATA$FILE_ROW_NUMBER,
        $1, $2, $4, $3, $5, $6,
        NULL, NULL, NULL, 'AUS', NULL, NULL,
        OBJECT_CONSTRUCT_KEEP_NULL(
            'Unique ID', $1,
            'Member Name', $2,
            'Tier Type', $3,
            'Date of Birth', $4,
            'Date of Enrollment', $5,
            'Date of Flight', $6
        )
    FROM @SKYPOINTS_DB.RAW.INGEST_STAGE
    (
        FILE_FORMAT => SKYPOINTS_DB.RAW.CSV_COMMA_FF,
        PATTERN => '.*AUS.*[.]csv'
    )
)
ON_ERROR = CONTINUE;
