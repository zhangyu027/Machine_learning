# Data card: public healthcare and pharmaceutical sources

## CDC NHSN historical weekly hospital respiratory data

Source: [historical dataset rhwp-grxi](https://data.cdc.gov/Public-Health-Surveillance/Weekly-Hospital-Respiratory-Data-HRD-Metrics-by-Ju/rhwp-grxi); [JSON resource](https://data.cdc.gov/resource/rhwp-grxi.json). The CDC describes this dataset as preserving metrics as originally published from November 2024, without weekly retrospective revisions. It contains aggregated measures and reporting coverage. This is preferable to revised data when studying forecast origins.

Expected API columns are jurisdiction, weekendingdate, totalconfflunewadm (flu), totalconfc19newadm (COVID-19), totalconfrsvnewadm (RSV). The actual V1 API schema, snapshot and complete 12-series panel were verified against supplied artifacts; no reporting-coverage adjustment was performed. The collector prints all fields; preparation fails if fields are absent. No alternative dataset is silently substituted.

The raw local JSON is a deterministic serialization of the retrieved records, not a hash of the HTTP response bytes. Manifest includes URL, query, time, count and SHA256. Collector stops at the response limit rather than silently truncating. Keep snapshots immutable and use distinct paths. The study uses a fixed state/disease cohort, the common week-ending Saturday range with known values, and rejects internal gaps or duplicate state-week keys. Edge exclusions and range are recorded. This is a retrospective complete-panel selection, not proof that the cohort could have been selected in real time.

Potential limitations: reporting delays, nonreporting/suppression, variable jurisdiction coverage, changes in reporting policy, case definitions and counts, scale differences, small number of seasons, and lack of hospital-level operational data. First release is not necessarily final truth. V1 does not adjust for reporting coverage or perform hospital-level analysis; no patient records are used. Confirm terms and attribution before redistributing downloaded data.

## openFDA drug shortage snapshots

Source: [openFDA drug shortages documentation](https://open.fda.gov/apis/drug/drugshortages/), [API](https://api.fda.gov/drug/shortages.json). Each paginated response is stored locally with retrieval time, count and checksum. Count consistency is checked across pages, but the API can change during pagination. It is not guaranteed to be a transactionally consistent snapshot. Records can be revised after publication.

The snapshot reports drug shortage-related records and statuses from the API, not sales, units demanded, individual drugs uniquely counted, or future status labels. Do not treat current status or record update date as a full historical as-of panel. Longitudinal analysis requires a defensible identity key, deduplication, consistent collection schedule, vintage tracking, retrospective censoring audit, verified sufficient observations and a specifically defined forecast target. These are future work. No model or quantitative shortage prediction is claimed.

## Data handling

No raw records, derived time series, model weights or credentials in Git. Only aggregate research results after validation. Public API use does not imply affiliation with, approval by or endorsement from CDC/FDA or industry partners.
