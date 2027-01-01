# Data card — TDC hERG (Wang)

Public source: [dataset](https://pytdc.arcell.ai/datasets/tox/hERG), [Dataverse DOI](https://doi.org/10.7910/DVN/21LKWG), [file API](https://dataverse.harvard.edu/api/access/datafile/4259588). Data file ID 4259588 and tab format are recorded in [TDC metadata](https://tdc.readthedocs.io/en/main/_modules/tdc/metadata.html). Dataset described as 648 molecular records with binary blocker/non-blocker labels; CC BY 4.0 per current TDC dataset page. Attribute TDC and Wang et al. 2016. No live download verified by developer.

Original raw bytes hashed; frozen snapshot and source URL, method, retrieval time, row count recorded. Input expects Drug_ID, Drug (SMILES) and Y. Invalid molecules are counted and removed; canonical parent, uncharge, tautomer canonicalization and non-isomeric SMILES are conservative preprocessing choices. This may collapse distinct stereoisomers, salts or tautomers with different properties; conflicting labels are excluded, not adjudicated. Consistent duplicates collapse to one canonical row. Murcko scaffold groups are mutually exclusive across split; all acyclic compounds share one group. The resulting benchmark differs from official TDC leaderboard splits and does not claim leaderboard comparability.

Labels reflect assay-based molecular activity, not patient outcomes. Sources may vary in conditions, censoring, thresholds, chemical series and measurement error. Original assay/study temporal metadata and reporting completeness are not modeled. Scaffold groups do not rule out chemically similar compounds, assay overlap, analog series or selection bias. Fingerprint collisions and representation loss are possible.

No patient data, raw compounds, per-compound scores or checkpoint files committed. Use only for retrospective research, not biological safety decisions.

## Alternative source

The explicitly selected scikit-fingerprints [TDC_herg CSV mirror](https://huggingface.co/datasets/scikit-fingerprints/TDC_herg/blob/78955e93ddb84b5797bfa066d12ff85337d5c484/tdc_herg.csv) is pinned to revision 78955e93ddb84b5797bfa066d12ff85337d5c484. Its original CSV is retained and hashed; normalization maps SMILES to Drug, retains Y and generates row IDs (not features). Verify 648 rows and binary labels. This is a separately attributed distribution, not a verified byte-identical Dataverse snapshot. Live mirror download pending user execution.
