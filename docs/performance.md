# Synchronous performance: measurements and next steps

The performance suite exercises real Flask and FastAPI requests against SQLite,
including SQL execution, ORM loading, authorization and JSON response rendering.
It found and fixes an eager-loading bug in `safrs/jsonapi_filters.py:create_query`:
SQLAlchemy stores `lazy` on `RelationshipProperty`, not `InstrumentedAttribute`.
The previous lookup silently skipped the `OPTIMIZED_LOADING` loader options on
real mapped models. Existing mocks supplied `.lazy` on the attribute and missed
the problem.

The fix reads the mapper relationship metadata and retains the existing joined
loader strategy, supported loader modes, include limits and authorization paths.
Dynamic, noload and raise relationships still do not receive eager-load options.
Async execution and concurrency changes are outside this work.

## Run the telemetry tests

From the package repository, using an environment with its test dependencies:

```sh
python -m pytest tests/performance --perf-report=/tmp/safrs-performance.json
```

There are no extra benchmark dependencies. The default is one unmeasured warmup
and five measured requests per workload. A larger diagnostic run is:

```sh
python -m pytest tests/performance --perf-samples=30 \
  --perf-report=/tmp/safrs-performance.json \
  --junitxml=/tmp/safrs-performance.xml -o junit_family=legacy
```

Use a separate invocation for Python allocation measurements:

```sh
python -m pytest tests/performance --perf-memory --perf-samples=3 \
  --perf-report=/tmp/safrs-performance-memory.json
```

Run serially, without pytest-xdist, coverage, a profiler or unrelated load when
comparing latency. Run coverage separately when validating the collector. In the
example workspace, the equivalent container command after merging is:

```sh
./run.sh test safrs/tests/performance --perf-report=/app/safrs-performance.json
```

That workspace command enables coverage, so its timings are diagnostic only.
The workspace watcher (`/tmp/run_safrs_tests`) runs the default integration suite;
it does not automatically discover package tests under `safrs/tests/performance`.

The terminal table and optional JSON report contain p50/p95 request latency,
process CPU time, cursor execution time, SQL counts, COUNT query counts,
repeated SQL shapes, ORM instance loads and response bytes. Raw samples and
environment metadata are retained, including the imported package path, Git
revision and a source-content hash that distinguishes uncommitted code. JUnit
gets a `performance` test property. Assertions check response contents, query
ceilings and loaded-object counts; there are no wall-clock pass/fail thresholds.
Failed assertions are marked in the JSON report and its process exit status.

Each request starts with an empty ORM session. Database seeding, route exposure,
warmup, session reset and response JSON parsing are outside the measured window.
FastAPI uses a persistent test-client context and avoids redirects. SQLite uses
an in-memory database; framework and database caches remain warm. This is not
a cold-disk, remote-database, throughput or concurrency benchmark.

Cursor timing excludes fetching rows and ORM hydration, so it cannot be treated
as total database time. Process CPU includes all threads. Memory mode reports
peak traced Python allocations, not RSS or native database allocations, and
substantially distorts latency. Event listeners add some overhead even without
memory tracing. SQL parameters and statements are not included in reports.
With five samples, nearest-rank p95 is simply the maximum sample; use larger
runs and repeated experiments before drawing timing conclusions.

## Findings

Measurements below used 80 parents, 12 children and 8 labels per parent, with a
2 KiB parent description, SQLAlchemy 2.0.48 and SQLite 3.45.1 on Python 3.12.3.
The local before/after Flask runs used three/five samples respectively; these
are illustrative observations, not stable latency targets. Container validation
also confirmed the query ceilings on both adapters.

| Request | SQL before | SQL after | Local p50 before → after |
| --- | ---: | ---: | ---: |
| 25 parents, no includes | 2 | 2 | 8.76 → 8.77 ms |
| 25 parents, `include=children` | 27 | 2 | 81.21 → 73.72 ms |
| 25 parents, `include=children.parent` | 27 | 2 | 89.69 → 79.39 ms |
| 25 parents, `include=children,labels` | 52 | 2 | 122.38 → 123.70 ms |

The sibling-collection result matters: fewer queries do not always mean less
work. Join multiplication can offset saved round trips on a local database.

### 1. Make collection loader strategy configurable

`create_query` currently uses joined loading for all supported relationships,
including mappings configured with `lazy="selectin"`. With sibling collections,
the fixture's join produces a calculated 25 × 12 × 8 = 2,400 result rows for
525 distinct ORM objects. A select-in strategy retrieves those objects across
four queries including the count, without the cross product.

`test_loader_comparison` now selects the public select-in setting and
compares the complete response with the default joined loading. The initial local
25-parent sibling experiment measured p50 123.70 ms for joined loading and
109.31 ms for select-in loading. In a separate allocation run, median peak traced
memory fell from approximately 6.18 MB to 1.48 MB. Container timing results were
mixed, so this establishes a promising memory tradeoff rather than a universal
latency win.

`RELATIONSHIP_LOAD_STRATEGY` now accepts `joined` (the unchanged default),
`selectin`, and `auto`. Auto uses joined loading for to-one edges and select-in
loading for to-many edges. Both adapters use this shared include planner,
including nested and overlapping paths. Special `dynamic`, `noload`, `raise`,
and write-only loaders retain their semantics. Composite-key paths fall back
to joined loading on SQL Server and SQLite versions before 3.15, avoiding
unsupported tuple-IN expressions. General subquery loading remains deferred
because paginated subquery loaders require a separate stable-ordering plan.
See SQLAlchemy's
[relationship loading guidance](https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html#what-kind-of-loading-to-use).

For Flask, set these values in `app.config`. For a standalone FastAPI app, set
the shared `safrs.SAFRS` defaults before serving requests:

```python
app.config["RELATIONSHIP_LOAD_STRATEGY"] = "auto"  # Flask
safrs.SAFRS.RELATIONSHIP_LOAD_STRATEGY = "auto"  # FastAPI
```

Keep `OPTIMIZED_LOADING=True` to enable this planner. Loader selection is
server-owned; it is not a new client query parameter.

### 2. Batch Flask relationship-list filtering

Previously, `jsonapi_formatting.jsonapi_filter_list` executed a primary-key filter
for every child in an already-loaded relationship: returning five of twelve
children cost **14 SQL statements and 13 ORM loads** on Flask. FastAPI could
also load an entire ordinary relationship before slicing it.

Both adapters now query ordinary relationship membership with the mapping's
actual join before filtering, counting, sorting, and pagination. Returning five
children uses **3 SQL statements and 6 ORM loads**, including the parent.
Tests cover 5, 50 and 500 candidate children, secondary tables, composite keys,
scope filtering and Python-policy rejection before metadata. Flask's existing
page-length metadata is preserved. Navigation links on both adapters stay
on the owning relationship and use offset and limit, including when the
original request used number and size.
FastAPI also intersects model-wide JSON-filter results with relationship
membership, preventing a filter from returning another parent's children.

Already-materialized homogeneous lists with built-in filtering use bounded
primary-key batches (at most 200 bound key values per batch). Custom filters,
field-policy hooks, heterogeneous lists and custom/limited queries retain the
legacy path. Special relationship loaders, custom descriptors/collections and
pending collection edits retain collection semantics. Python authorization
policies still use their bounded materialization fallback.

#### Paging nested includes

Use ordinary collection parameters on a direct relationship route, for example
`GET /parents/1/children?page[number]=2&page[size]=2&sort=id`. To page an
included collection, use the ORM relationship name at each level.

For top-level numbered pagination, use positive integers. A malformed or
non-positive number falls back to page one. A malformed or non-positive
size leaves a valid explicit `page[limit]` in effect, or uses the configured
default. A valid explicit nonzero offset keeps precedence.

```http
GET /parents/?include=children.notes&page[children][number]=2&page[children][size]=2&page[notes][offset]=1&page[notes][limit]=2
```

This returns children three and four for each parent and notes two and three
for each selected child. Define a stable relationship `order_by` for repeatable
pages. The same relationship name uses the same page settings wherever it
appears. A to-one relationship is not sliced.

Each included collection defaults to offset zero and inherits the top-level
limit. A complete positive number and size pair selects a one-based page.
Explicit named offset and limit override the corresponding values, including
an explicit offset of zero. The normal request limits still apply. Totals for
included collections cover the scoped collection before slicing. Dynamic
batching applies the requested row range separately for each parent.

### 3. Reuse totals for dynamic-relationship warning counts

`SAFRSBase._s_related_collection_data` retains one authoritative count and derives
the warning count as `min(total, limit)` for standard queries without a prior
limit. It then fetches the limited rows. This removes one COUNT per eligible
dynamic include while preserving the existing warning threshold and exposed
totals. The computation uses SQL row cardinality rather than `len(objects)`,
because ORM result deduplication can hide duplicate joined rows.

Custom count/limit hooks, scopes with an existing limit, and negative limits
retain the original limited count query. These fallbacks preserve extension
behavior rather than assuming every query has standard count semantics.

An isolated local Flask run with three samples per workload confirmed:

| Included parents | SQL before | SQL after | COUNTs before | COUNTs after |
| --- | ---: | ---: | ---: | ---: |
| 5 | 17 | 12 | 11 | 6 |
| 25 | 77 | 52 | 51 | 26 |

Response sizes and ORM loads were unchanged. These measurements establish a
query reduction; the short local runs are not a stable latency comparison.
The 28 real-SQL regression cases cover scope visibility, warning boundaries,
duplicate SQL rows, custom hooks, pre-limited scopes, zero/negative Flask limits,
programmatic defaults, disabled relationships, and registered-target permissions.
Together with the performance suite, 86 container tests pass across Flask and
FastAPI. The affected helper has 100% statement and branch coverage (44 statements
and 18 branches); this is function coverage, not a claim of full package coverage.
Both adapters confirm the 25-parent budget of 52 statements and 26 COUNTs.

Dynamic includes now additionally batch eligible root-page parents. Grouped
totals and a `row_number()` window query enforce the limit independently for
each parent. The 25-parent fixture uses **4 statements and 2 counts**, including
the root count/page, instead of the preceding O3 result of 52/26. Child ordering,
zero-child totals, warning thresholds and nested traversal remain equivalent.
A single dynamic relationship page continues to use three statements.

`DYNAMIC_INCLUDE_BATCHING=True` enables the conservative fast path by default;
set it to `False` to retain per-parent reads. Batches use at most 200 parent key
values. The initial implementation supports ordinary equality-joined dynamic
one-to-many relationships, including composite keys, and routes through the
target model's bind. SQLite 3.25+, PostgreSQL, MySQL 8+, MariaDB 10.2+, and SQL
Server have an eligible window-function path; actual database execution in this
validation uses SQLite, with dialect/version fallback tests for other cases.

Custom scopes or row/field/response policies, registered authorization models,
custom query classes, complex joins, inheritance and unsupported dialects use
the prior path. Results belong to one read response; no collection is marked
loaded and no permission decision is cached. Pending edits, changed scopes or
limits, flush, bulk DML, commit and rollback prevent stale prefetched rows from
being reused. Writes and programmatic non-request responses do not prepare
batches. General nested-parent and policy-aware batching remain future work.

### 4. Reduce repeated serialization metadata work

A cProfile run of five 25-parent sibling-include requests after the fix recorded
2,625 resource serializations and 5,250 calls to the class-level
`_s_jsonapi_attrs` expression. Attribute extraction consumed about 1.27 s of
2.32 s total profiled time; nested cumulative times must not be added together.
`get_config` was called 21,330 times. These are profiling observations, not
uninstrumented request latencies.

A first serialization optimization now avoids SQLAlchemy expression proxies
when internal code reads SAFRS's built-in attribute/relationship dictionaries.
`_class_metadata` directly evaluates the unchanged built-in hybrid expression;
it does not cache its result. Both attribute-map evaluations and every class,
instance, and relationship permission callback remain in their original order.
Readable-name membership uses a set while output fields retain their original
order.

Application overrides, custom hybrid descriptors/comparators, and metaclass
attribute hooks use normal attribute access. Public class-level hybrid access
is unchanged. Unknown reflection errors propagate instead of bypassing checks.
The 22 regression cases compare permission callback traces and field order with
the prior proxy path, alternate principals, and cover sparse fields, mapped
column names, inherited/write-only attributes, custom encoders, and extension
fallbacks. The new metadata helper has 100% statement and branch coverage.

In the two-row regression fixture, actual SQLAlchemy expression-proxy
constructions drop from 28 to 0 on both adapter paths. This is a deterministic
work-count assertion, independent of timing. Local request telemetry against
the preceding O3 baseline (`4cc0bb3`) used 15 samples per case after warmup,
without coverage or profiling during the measured requests:

| Adapter | Request | Process CPU p50 before → after |
| --- | --- | ---: |
| Flask | 25 parents, no includes | 23.89 → 20.41 ms |
| Flask | 25 parents, sibling children/labels | 274.93 → 268.94 ms |
| FastAPI | 25 parents, no includes | 21.98 → 17.83 ms |
| FastAPI | 25 parents, sibling children/labels | 218.56 → 201.34 ms |

SQL/count totals, ORM loads, and response byte sizes were unchanged. These are
short local observations, not universal latency targets: repeated pilot runs
varied, and the measured median CPU reduction ranges from about 2% to 19%.
No peak-RSS reduction is claimed from the proxy-construction count.

Further structural/request-owned reuse and parsing include paths/sparse fields
once per request remain separate work. Do **not** globally cache
permission-filtered fields or per-row decisions: callers can have different
field visibility. Keep row-dependent checks at their existing scope.

The example harness passes 398 tests with 8 skipped, including the new
serialization regressions. An optional package-wide sweep passes 433 tests and
has 15 failures in older error/debug expectations; all 15 failed cases reproduce
on the preceding `4cc0bb3` baseline. They are existing test debt, not a claim
that the complete package suite is green. Run that sweep from the package root
because some packaging/request tests use relative source paths.

Sparse fields already reduce the 25-parent Flask payload from 60,323 to 8,770
bytes, but still issue the same SQL and hydrate the same 25 objects. A future
column-projection optimization must account for computed attributes and policy
hooks that access omitted columns, or it could introduce deferred-column N+1s.

### Relationship read delivery: validation and measurements

The new relationship-read regression module contains 115 passing cases across
both adapters and direct ORM/session checks. The watched example harness passes
513 tests with 8 skipped. The shared `relationship_read.py` helper has 100%
statement/branch coverage (167 statements, 84 branches), and mypy passes all 43
source files. A package container sweep passes 548 tests with the same 15 existing
parser/error/debug expectation failures as the preceding O5 package baseline;
there are no new failures. This is not a claim of full-framework coverage or a
completely green package sweep.

Separate local baseline/candidate measurements used the same Python environment,
SQLite, cold ORM sessions, one warmup and 15 measured requests per case, without
coverage/profiling or overlapping validation jobs. Full normalized documents
match for the 500-child relationship page. The retained baseline is O5
`5edd55f`; imported runtime hashes distinguish it from the candidate.

| Request | Adapter | SQL before → after | ORM loads before → after | Median wall time before → after |
| --- | --- | ---: | ---: | ---: |
| Five-child page from 500 children | Flask | 502 → 3 | 501 → 6 | 217.82 → 8.73 ms |
| Five-child page from 500 children | FastAPI | 2 → 3 | 501 → 6 | 13.84 → 7.31 ms |
| Dynamic includes for 25 parents | Flask | 52 → 4 | 325 → 325 | 172.41 → 165.13 ms |
| Dynamic includes for 25 parents | FastAPI | 52 → 4 | 325 → 325 | 132.74 → 117.89 ms |

The additional SQL count in FastAPI replaces counting a fully materialized list.
It is a tradeoff: the twelve-child fixture measured 6.68 → 8.86 ms, while the
500-child fixture benefits from bounded ORM loading. These short SQLite timings
do not establish remote-database throughput, tail latency or universal speedups.

Within the candidate revision, switching the 25-parent sibling fixture from
joined to select-in loading measured 230.35 → 203.01 ms on Flask and
180.19 → 151.00 ms on FastAPI. SQL increases from two to four statements while
avoiding the 2,400-row cross product; both paths load 525 objects and return the
same documents. Separate three-sample tracing runs measured median peak Python
allocations of 6.18 → 1.44 MB on Flask and 6.21 → 1.50 MB on FastAPI, reductions
of approximately 77% and 76%. These are traced Python allocations, not peak RSS.

### 5. Benchmark pagination against production-sized data

Both adapters currently use a count and an offset/limit query for ordinary
collections. The telemetry covers filtered totals and later offsets, but this
small SQLite fixture cannot establish the cost of large counts, sorts or deep
offsets on PostgreSQL/MySQL. Inspect actual query plans and application indexes,
then benchmark large datasets. Optional cursor pagination or optional totals
would be API features requiring explicit contract decisions. Keep current scoped
counts and links correct while optimizing them.

The O6 first slice now removes ordinary column sorting from eligible pagination
count clones through a shared `query_count.py` helper. Both adapters retain the
original sorted page query and SQLAlchemy's existing SQL-row count semantics.
No predicate, join, authorization decision or bind is replaced. Standard complete
entity queries are eligible; custom classes/count/order/compile hooks, existing
limits/offsets, distinct/grouped/having queries, raw statements, scalar/multiple
projections, locking and textual/computed ordering keep their original behavior.

A feasibility probe needs only 32 items, 64 children and two tenants. Capturing
the scoped SQL, inspecting `EXPLAIN QUERY PLAN`, and counting warmed SQLite VM
instructions demonstrates the unnecessary work without a large database:

| Count shape | Result before/after | VM instructions before → after |
| --- | ---: | ---: |
| Tenant-scoped items | 16 | 324 → 60 |
| Joined rows representing 16 ORM identities | 32 | 677 → 173 |

Actual Flask/FastAPI collection/include requests preserve full normalized
responses and page SQL, with count work falling from 324–325 to 60–61 VM
instructions. Relationship count plans retain their distinct adapter shapes
while also eliminating the outer sort. A separate fixture-only index on
`(tenant_id, score, id)` preserves the page and reduces its VM work from 248 to
77. The framework never creates application indexes automatically.

VM instruction counts are not scanned-row counts or latency measurements.
SQLite plan text is diagnostic and may change between releases. These probes
validate the review method and count optimization; production-sized index
selection, offset scaling, database waits and pool/concurrency measurements
remain application-specific follow-ups. The 46 real-SQL/API regressions in
`tests/test_scoped_count_plans.py` cover query/permission fallbacks, including
authorization rejection and scan limits before metadata.

The default watcher passes 559 tests with 8 skipped. All 46 new regressions pass,
and the new helper has 100% statement/branch coverage (21 statements, 8 branches).
Mypy passes all 44 source files. The package container sweep passes 594 tests
with the same 15 existing parser/error/debug expectation failures as the previous
validated baseline; it has no new failures. Coverage here refers to the new
helper, not the full framework.

Similarly, `materialize_for_authorization` can turn a query into an in-memory
policy scan before pagination when a model needs row-dependent checks. Prefer
expressing eligible application policies through the existing query-scope hooks
where possible; never skip authorization to retain database pagination.

SQLAlchemy's [performance FAQ](https://docs.sqlalchemy.org/en/20/faq/performance.html)
explains the distinction between cursor execution, result fetching and ORM work
that these measurements are designed to expose.
