# Findings from the deep fuzz campaign

Tested SAFRS 9119cfc plus the fuzz-only changes in this directory on
2026-12-23. Framework files were unchanged.

## Resolved · Missing relationship targets allowed partial PATCH writes

Both adapters now check supplied relationship identifiers before applying resource attributes. The example below returns 404. The regression checks the attributes and page identifiers on a fresh GET. Unsupported replacements return 403 without changing the resource. Use the existing relationship endpoint for a replacement. Attribute-only requests and unchanged authorized linkage remain supported.

The Docker smoke profile passed all 41 tests after the fix, including the original property on Flask and FastAPI. The deep campaign below describes the earlier revision and has not been rerun.

### Original reproduction

Reproduced on Flask and FastAPI with the synthetic Shelf, Volume and Leaf
models in http_properties.py. This also extends the existing JSON:API audit's
partial-write finding to a to-many relationship.

PATCH /volumes/11/ with Content-Type application/vnd.api+json and this body

    {"data":{"type":"Volume","id":"11","attributes":{"rank":0},
      "relationships":{"pages":{"data":[{"type":"Leaf","id":"999999"}]}}}}

Leaf 999999 does not exist. Before the request, Volume 11 has rank 2 and
pages 111–114. Both adapters returned HTTP 200. A fresh GET with include=pages
showed rank 0 while the original four pages remained. The relationship
replacement was not applied, while the attribute update persisted.

Expected behavior is a controlled client error and an unchanged resource.
The strict property failed on both adapters before the fix. It remains enabled.

Reproduce from the Docker test launcher directory

    ./run.sh fuzz -k invalid_relationship --hypothesis-show-statistics

Hypothesis minimized rank to 0 for each adapter. With Hypothesis 6.151.9 the
printed reproduction blob is b'AEEA'. The request above is sufficient for a
manual reproducer using the synthetic fixture.

Retained evidence is in /Volumes/BACKUP-APFS/safrs-example/results/3905/suite.log.
The GET response after PATCH establishes persistence independently of the PATCH
response. The campaign uses in-memory SQLite and in-process application clients.

## Other campaign observations

Backend parity passed for supported filter, sort, pagination and include queries.
Unknown sort fields retain the previously documented adapter difference.
The arbitrary-query and recursive JSON filter checks did not observe HTTP 500s.
Unicode and null round trips passed for both adapters.

Deep limits were 10,000 examples per ordinary property, 1,000 state sequences
per adapter and up to 30 steps per sequence. Finite strategies exhaust sooner.
The campaign ran in batches. Runs 3903 and 3904 were deliberately interrupted
after completed properties while tuning expensive fixtures. Their verbose logs
retain completed PASS results. Run 3905 completed Unicode and bug probes.
Do not interpret the interrupted runs as successful whole-suite receipts.
