# Later synthetic threshold-rule validation

The project conversation recorded the following rule on 28 December 2026:

- Rule name: **IRIC Demo Shop synthetic failed logins**
- Rule type: threshold
- Threshold: at least 3 matching test records
- Observed `kibana.alert.threshold_result.count`: 3
- Observed result: one low-severity alert, risk score 21

The test used synthetic failed-login records in the academic lab. It is
separate from the original 23-rule NDJSON package. The live rule ID, index
selection, schedule, look-back and complete query must be recovered from a
live Kibana export; this document is evidence, not an importable rule file.
