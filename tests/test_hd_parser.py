import pytest
from sky_points.hd_parser import parse_hd_lines

def test_parse_pdf_10_field_layout():
    lines = [
      "H|Member_Name|Member_Id|Enrollment_Date|Last_Flight_Date|Tier_Code|Agent_Name|State|Country|DOB|Is_Active",
      "D|Elena|223457|20101012|20121013|GLD|Sam|CA|USA|03051985|A"
    ]
    rows = parse_hd_lines(lines)
    assert rows[0]["member_id"] == "223457"
    assert rows[0]["country"] == "USA"
    assert "post_code" not in rows[0]

def test_parse_11_field_layout_with_post_code():
    lines = [
      "H|Member_Name|Member_Id|Enrollment_Date|Last_Flight_Date|Tier_Code|Agent_Name|State|Country|Post_Code|DOB|Is_Active",
      "D|Elena|223457|20101012|20121013|GLD|Sam|CA|USA|90210|03051985|A"
    ]
    assert parse_hd_lines(lines)[0]["post_code"] == "90210"

def test_detail_field_count_mismatch_is_preserved_for_quarantine():
    rows = parse_hd_lines([
      "H|Member_Name|Member_Id|Enrollment_Date|Last_Flight_Date|Tier_Code|Agent_Name|State|Country|DOB|Is_Active",
      "D|Elena|223457|20101012"
    ])
    assert "DETAIL_FIELD_COUNT_MISMATCH" in rows[0]["__parse_errors"]

def test_detail_before_header_fails():
    with pytest.raises(ValueError):
        parse_hd_lines(["D|Elena|223457"])

def test_missing_member_id_is_preserved_for_quarantine():
    rows = parse_hd_lines([
      "H|Member_Name|Member_Id|Enrollment_Date|Last_Flight_Date|Tier_Code|Agent_Name|State|Country|DOB|Is_Active",
      "D|Elena||20101012|20121013|GLD|Sam|CA|USA|03051985|A"
    ])
    assert rows[0]["member_id"] == ""


def test_parse_all_five_assessment_sample_records():
    lines = [
        "H|Member_Name|Member_Id|Enrollment_Date|Last_Flight_Date|Tier_Code|Agent_Name|State|Country|DOB|Is_Active",
        "D|Elena|223457|20101012|20121013|GLD|Sam|CA|USA|03051985|A",
        "D|Ravi|223458|20101012|20121013|SLV|Sam|TN|IND|03051985|A",
        "D|Mateo|223459|20101012|20121013|GLD|Sam|NCR|PHIL|03051985|A",
        "D|Nora|22345|20101012|20121013|PLT|Sam|ONT|CAN|03051985|A",
        "D|Jacob|2256|20101012|20121013|SLV|Sam|VIC|AU|03051985|A",
    ]

    rows = parse_hd_lines(lines)

    assert len(rows) == 5
    assert [row["member_name"] for row in rows] == [
        "Elena", "Ravi", "Mateo", "Nora", "Jacob"
    ]
    assert [row["country"] for row in rows] == [
        "USA", "IND", "PHIL", "CAN", "AU"
    ]
    assert all(not row["__parse_errors"] for row in rows)

