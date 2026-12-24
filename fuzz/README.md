# Fuzz campaigns

Run from /Volumes/BACKUP-APFS/safrs-example with Docker available.

    ./run.sh fuzz --hypothesis-show-statistics
    SAFRS_FUZZ_PROFILE=standard ./run.sh fuzz --hypothesis-show-statistics
    SAFRS_FUZZ_PROFILE=deep ./run.sh fuzz --hypothesis-show-statistics
    SAFRS_FUZZ_PROFILE=overnight ./run.sh fuzz --hypothesis-show-statistics

Profiles set maximum examples per property and state machine step counts.

| Profile | Property examples | State sequences per backend | Steps |
| --- | ---: | ---: | ---: |
| smoke | 40 | 40 | 10 |
| standard | 1,000 | 100 | 20 |
| deep | 10,000 | 1,000 | 30 |
| overnight | 100,000 | 10,000 | 75 |

Finite strategies can exhaust sooner. Generation is randomized. Runtime depends
on shrinking, database setup and input complexity. No fixed duration is promised.
Use pytest's --hypothesis-seed=NUMBER to reproduce a campaign, or the reproduction
blob printed for a failure. The launcher retains the Hypothesis example database
in the Docker volume safrs-fuzz-corpus, mounted at /fuzz-corpus.
Failures remain strict failures. Run with --hypothesis-show-statistics to inspect
actual generation counts.

HTTP tests use real application routes and isolated in-memory SQLite databases
through Flask and FastAPI test clients. They do not measure network deployment
behavior or PostgreSQL semantics. Parity compares resource attributes and linkage
for supported filtering, sorting, pagination and includes. Absolute URL origins
are excluded from the comparison. Unknown sort fields return 400 on both adapters in strict mode. In legacy
mode the FastAPI adapter skips the unknown field and applies the remaining sort terms.

State machines generate successful attribute updates, rejected identity changes,
creation and deletion. An invariant checks all original rows after every rule.
Additional properties test recursive filter JSON, arbitrary query values,
Unicode and null round trips, and rejection of missing relationship targets
without partial attribute writes.

These tests remain separate from normal coverage runs. They may expose existing
framework bugs and intentionally fail when their assertions are violated.
