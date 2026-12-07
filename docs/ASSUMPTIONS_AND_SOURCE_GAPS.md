# Assumptions and source gaps

1. Only three CSV extracts and the assessment PDF were supplied. No separate daily H/D file or redemption JSON feed was uploaded.
2. H/D parser supports the two layouts inferable from the PDF: 10 fields in the printed sample and 11 fields in the field-definition table (including Post_Code).
3. The assessment's sample header omits Post_Code although its field-definition table includes it.
4. The PDF marks Member Name as a key, but the implementation uses Member_Id as the logical identity because names can change and are not unique. Member_Name remains mandatory.
5. Country CSVs reuse IDs 1–3 with different names. They are not treated as one global member; country-qualified keys prevent false merges.
6. A real country migration requires a stable global member ID and an authoritative effective/update timestamp. Neither is demonstrated by the CSV extracts. A synthetic test proves the intended rule.
7. No source timestamp is defined for latest-record-wins. The SQL fallback is record_effective_ts, last_flight_date, enrollment_date, ingestion_ts. Confirm with source owner.
8. USA compact dates are parsed as M[M]D[D]YYYY. This is inferred from examples such as 6152022 and must be confirmed.
9. For Australia, invalid date 2021-13-13 is quarantined. Null DOB is permitted by the PDF's mandatory flag.
10. Country-specific outputs are views over one canonical target table. If the evaluator explicitly requires physical country tables, replace views with generated physical tables/procedures while retaining one transformation implementation.
