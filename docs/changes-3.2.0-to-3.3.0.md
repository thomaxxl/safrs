# Complete change inventory: PyPI 3.2.0 to current 3.3.0 source

Candidate: `fee1cdb61e1aa5bb21a6dd1148b30e2b7501b461`. Baseline tag: `0c2af4af9d29af9b59e8f1739c529e95a27fb766`.

See [release notes](../RELEASE_NOTES.md) for behavior and migration details.

## Baseline verification

The published wheel and source distribution were downloaded from the version-specific [PyPI metadata endpoint](https://pypi.org/pypi/safrs/3.2.0/json). Artifact SHA-256 values were independently recomputed and matched PyPI metadata. All 38 wheel Python modules match the 3.2.0 Git tag byte for byte. Of 46 shared tracked sdist files, only setup.cfg differs: the sdist adds generated egg_info settings. Repository-only examples, tests and docs are compared against the tag, not misrepresented as files installed by pip.

- `safrs-3.2.0-py3-none-any.whl`: `ab0b9e52534b40c6b4617d05a7a362695a536843c4b9f6597dd6547bbd25736e` (uploaded 2026-03-09T09:02:56.100023Z).
- `safrs-3.2.0.tar.gz`: `19cdce80fd0abc17320b313ba61721c0e3591b56aa16ff424efbb1f3bc43f73c` (uploaded 2026-03-09T09:02:57.649312Z).

## Every tracked file changed

122 files changed. Git counts 21,783 additions and 7,499 deletions against the verified tag. A = added, M = modified. Paths and counts exclude these newly authored release documents and ignored build/cache artifacts.

| Status | File | Added lines | Deleted lines |
| --- | --- | ---: | ---: |
| M | [.github/workflows/python-app.yml](../.github/workflows/python-app.yml) | 50 | 22 |
| M | [.gitignore](../.gitignore) | 2 | 0 |
| M | [README.md](../README.md) | 28 | 3 |
| A | [docs/authorization-registry.md](../docs/authorization-registry.md) | 150 | 0 |
| A | [docs/fastapi-parity.md](../docs/fastapi-parity.md) | 37 | 0 |
| A | [docs/fastapi-security.md](../docs/fastapi-security.md) | 197 | 0 |
| M | [docs/filtering.md](../docs/filtering.md) | 28 | 3 |
| A | [docs/performance.md](../docs/performance.md) | 389 | 0 |
| A | [docs/security-hardening.md](../docs/security-hardening.md) | 62 | 0 |
| M | [examples/README.md](../examples/README.md) | 15 | 1 |
| M | [examples/authentication/demo_jwt.py](../examples/authentication/demo_jwt.py) | 2 | 2 |
| M | [examples/demo_fastapi.py](../examples/demo_fastapi.py) | 2 | 1 |
| M | [examples/demo_pythonanywhere_com.py](../examples/demo_pythonanywhere_com.py) | 2 | 0 |
| M | [examples/docker_fastapi_demo/Dockerfile](../examples/docker_fastapi_demo/Dockerfile) | 11 | 4 |
| M | [examples/docker_fastapi_demo/README.md](../examples/docker_fastapi_demo/README.md) | 19 | 1 |
| M | [examples/docker_fastapi_demo/docker-compose.dev.yml](../examples/docker_fastapi_demo/docker-compose.dev.yml) | 1 | 0 |
| M | [examples/docker_fastapi_demo/docker-compose.yml](../examples/docker_fastapi_demo/docker-compose.yml) | 1 | 0 |
| M | [examples/docker_fastapi_demo/entrypoint.sh](../examples/docker_fastapi_demo/entrypoint.sh) | 40 | 2 |
| M | [examples/docker_fastapi_demo/examples/authentication/demo_jwt.py](../examples/docker_fastapi_demo/examples/authentication/demo_jwt.py) | 2 | 1 |
| M | [examples/docker_fastapi_demo/examples/mini_examples/ex06_filtering.py](../examples/docker_fastapi_demo/examples/mini_examples/ex06_filtering.py) | 2 | 1 |
| M | [examples/docker_fastapi_demo/frontend/package-lock.json](../examples/docker_fastapi_demo/frontend/package-lock.json) | 868 | 1336 |
| M | [examples/docker_fastapi_demo/frontend/package.json](../examples/docker_fastapi_demo/frontend/package.json) | 13 | 4 |
| M | [examples/docker_fastapi_demo/vendor/safrs-jsonapi-client/package-lock.json](../examples/docker_fastapi_demo/vendor/safrs-jsonapi-client/package-lock.json) | 20 | 4818 |
| M | [examples/docker_fastapi_demo/vendor/safrs-jsonapi-client/package.json](../examples/docker_fastapi_demo/vendor/safrs-jsonapi-client/package.json) | 1 | 1 |
| M | [examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/api.py](../examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/api.py) | 9 | 26 |
| M | [examples/docker_sqlite_demo/demo_app.py](../examples/docker_sqlite_demo/demo_app.py) | 2 | 1 |
| M | [examples/mini_examples/ex08_rpc.py](../examples/mini_examples/ex08_rpc.py) | 40 | 16 |
| A | [examples/mini_examples/ex17_authorization_registry.py](../examples/mini_examples/ex17_authorization_registry.py) | 69 | 0 |
| A | [fuzz/BUGS.md](../fuzz/BUGS.md) | 55 | 0 |
| A | [fuzz/README.md](../fuzz/README.md) | 41 | 0 |
| A | [fuzz/campaign.py](../fuzz/campaign.py) | 171 | 0 |
| A | [fuzz/conftest.py](../fuzz/conftest.py) | 15 | 0 |
| A | [fuzz/http_properties.py](../fuzz/http_properties.py) | 276 | 0 |
| A | [fuzz/properties.py](../fuzz/properties.py) | 222 | 0 |
| M | [pyproject.toml](../pyproject.toml) | 1 | 1 |
| M | [requirements.txt](../requirements.txt) | 2 | 2 |
| M | [safrs/__about__.py](../safrs/__about__.py) | 1 | 1 |
| M | [safrs/__init__.py](../safrs/__init__.py) | 8 | 0 |
| A | [safrs/_legacy_json.py](../safrs/_legacy_json.py) | 132 | 0 |
| M | [safrs/api_doc.py](../safrs/api_doc.py) | 67 | 4 |
| M | [safrs/api_methods.py](../safrs/api_methods.py) | 47 | 19 |
| M | [safrs/attr_parse.py](../safrs/attr_parse.py) | 15 | 27 |
| A | [safrs/authorization.py](../safrs/authorization.py) | 1137 | 0 |
| M | [safrs/base.py](../safrs/base.py) | 1049 | 125 |
| M | [safrs/config.py](../safrs/config.py) | 33 | 6 |
| M | [safrs/errors.py](../safrs/errors.py) | 15 | 40 |
| M | [safrs/fastapi/api.py](../safrs/fastapi/api.py) | 1252 | 415 |
| A | [safrs/fastapi/authorization.py](../safrs/fastapi/authorization.py) | 179 | 0 |
| M | [safrs/fastapi/relationships.py](../safrs/fastapi/relationships.py) | 12 | 2 |
| M | [safrs/fastapi/schemas/examples.py](../safrs/fastapi/schemas/examples.py) | 34 | 5 |
| M | [safrs/fastapi/schemas/from_sqlalchemy.py](../safrs/fastapi/schemas/from_sqlalchemy.py) | 72 | 18 |
| M | [safrs/fastapi/schemas/jsonapi_primitives.py](../safrs/fastapi/schemas/jsonapi_primitives.py) | 16 | 2 |
| M | [safrs/fastapi/schemas/registry.py](../safrs/fastapi/schemas/registry.py) | 74 | 21 |
| M | [safrs/filtering.py](../safrs/filtering.py) | 342 | 38 |
| M | [safrs/json_encoder.py](../safrs/json_encoder.py) | 1 | 1 |
| M | [safrs/jsonapi.py](../safrs/jsonapi.py) | 311 | 116 |
| M | [safrs/jsonapi_attr.py](../safrs/jsonapi_attr.py) | 71 | 6 |
| M | [safrs/jsonapi_context.py](../safrs/jsonapi_context.py) | 32 | 16 |
| M | [safrs/jsonapi_filters.py](../safrs/jsonapi_filters.py) | 159 | 46 |
| M | [safrs/jsonapi_formatting.py](../safrs/jsonapi_formatting.py) | 66 | 41 |
| M | [safrs/model_config.py](../safrs/model_config.py) | 2 | 0 |
| A | [safrs/query_count.py](../safrs/query_count.py) | 56 | 0 |
| A | [safrs/relationship_read.py](../safrs/relationship_read.py) | 242 | 0 |
| M | [safrs/request.py](../safrs/request.py) | 63 | 23 |
| A | [safrs/rpc.py](../safrs/rpc.py) | 154 | 0 |
| A | [safrs/runtime.py](../safrs/runtime.py) | 46 | 0 |
| M | [safrs/safrs_api.py](../safrs/safrs_api.py) | 289 | 52 |
| M | [safrs/safrs_init.py](../safrs/safrs_init.py) | 101 | 6 |
| M | [safrs/safrs_types.py](../safrs/safrs_types.py) | 65 | 34 |
| M | [safrs/swagger_doc.py](../safrs/swagger_doc.py) | 116 | 154 |
| M | [safrs/tx.py](../safrs/tx.py) | 42 | 4 |
| M | [safrs/util.py](../safrs/util.py) | 10 | 0 |
| M | [setup.py](../setup.py) | 1 | 1 |
| A | [tests/check_fastapi_logicbank.py](../tests/check_fastapi_logicbank.py) | 55 | 0 |
| A | [tests/jsonapi/README.md](../tests/jsonapi/README.md) | 69 | 0 |
| A | [tests/jsonapi/app.py](../tests/jsonapi/app.py) | 96 | 0 |
| A | [tests/jsonapi/audit.py](../tests/jsonapi/audit.py) | 185 | 0 |
| A | [tests/jsonapi/test_baseline.py](../tests/jsonapi/test_baseline.py) | 41 | 0 |
| A | [tests/performance/conftest.py](../tests/performance/conftest.py) | 123 | 0 |
| A | [tests/performance/perf_telemetry.py](../tests/performance/perf_telemetry.py) | 105 | 0 |
| A | [tests/performance/test_requests.py](../tests/performance/test_requests.py) | 250 | 0 |
| A | [tests/performance/test_telemetry.py](../tests/performance/test_telemetry.py) | 130 | 0 |
| A | [tests/test_adapter_edge_contracts.py](../tests/test_adapter_edge_contracts.py) | 163 | 0 |
| A | [tests/test_api_doc_jabase.py](../tests/test_api_doc_jabase.py) | 140 | 0 |
| A | [tests/test_attr_parse.py](../tests/test_attr_parse.py) | 174 | 0 |
| A | [tests/test_attribute_parsing_parity.py](../tests/test_attribute_parsing_parity.py) | 126 | 0 |
| A | [tests/test_authorization_registry.py](../tests/test_authorization_registry.py) | 1332 | 0 |
| A | [tests/test_demo_dependency_hygiene.py](../tests/test_demo_dependency_hygiene.py) | 88 | 0 |
| A | [tests/test_docs_security.py](../tests/test_docs_security.py) | 237 | 0 |
| A | [tests/test_fastapi_authorization_contract.py](../tests/test_fastapi_authorization_contract.py) | 638 | 0 |
| A | [tests/test_fastapi_dependencies.py](../tests/test_fastapi_dependencies.py) | 497 | 0 |
| M | [tests/test_fastapi_error_handling.py](../tests/test_fastapi_error_handling.py) | 102 | 25 |
| M | [tests/test_fastapi_jsonapi_shape.py](../tests/test_fastapi_jsonapi_shape.py) | 46 | 2 |
| M | [tests/test_fastapi_parity_semantics.py](../tests/test_fastapi_parity_semantics.py) | 189 | 1 |
| A | [tests/test_fastapi_request_attr_docs.py](../tests/test_fastapi_request_attr_docs.py) | 279 | 0 |
| A | [tests/test_fastapi_session_factory.py](../tests/test_fastapi_session_factory.py) | 249 | 0 |
| A | [tests/test_fastapi_tag_descriptions.py](../tests/test_fastapi_tag_descriptions.py) | 56 | 0 |
| A | [tests/test_fastapi_transactions.py](../tests/test_fastapi_transactions.py) | 89 | 0 |
| A | [tests/test_filtering_edge_coverage.py](../tests/test_filtering_edge_coverage.py) | 289 | 0 |
| M | [tests/test_flask_jsonapi_contract_docs.py](../tests/test_flask_jsonapi_contract_docs.py) | 96 | 0 |
| A | [tests/test_json_type_upgrade.py](../tests/test_json_type_upgrade.py) | 113 | 0 |
| A | [tests/test_jsonapi_attr_runtime.py](../tests/test_jsonapi_attr_runtime.py) | 173 | 0 |
| A | [tests/test_jsonapi_filters_context.py](../tests/test_jsonapi_filters_context.py) | 254 | 0 |
| A | [tests/test_openapi_helper_coverage.py](../tests/test_openapi_helper_coverage.py) | 246 | 0 |
| M | [tests/test_packaging_extras.py](../tests/test_packaging_extras.py) | 10 | 2 |
| A | [tests/test_policy_boundaries.py](../tests/test_policy_boundaries.py) | 355 | 0 |
| A | [tests/test_policy_filter_contracts.py](../tests/test_policy_filter_contracts.py) | 265 | 0 |
| A | [tests/test_relationship_include_count.py](../tests/test_relationship_include_count.py) | 251 | 0 |
| A | [tests/test_relationship_read_optimization.py](../tests/test_relationship_read_optimization.py) | 881 | 0 |
| A | [tests/test_request_edge_contracts.py](../tests/test_request_edge_contracts.py) | 331 | 0 |
| A | [tests/test_rpc_runtime.py](../tests/test_rpc_runtime.py) | 276 | 0 |
| A | [tests/test_runtime_helper_coverage.py](../tests/test_runtime_helper_coverage.py) | 231 | 0 |
| A | [tests/test_schema_edge_contracts.py](../tests/test_schema_edge_contracts.py) | 162 | 0 |
| A | [tests/test_scoped_count_plans.py](../tests/test_scoped_count_plans.py) | 373 | 0 |
| A | [tests/test_security_reassessment.py](../tests/test_security_reassessment.py) | 410 | 0 |
| A | [tests/test_security_regressions.py](../tests/test_security_regressions.py) | 1419 | 0 |
| A | [tests/test_serialization_metadata.py](../tests/test_serialization_metadata.py) | 296 | 0 |
| A | [tests/test_target_authorization.py](../tests/test_target_authorization.py) | 499 | 0 |
| A | [tmp/fastapi_app.py](../tmp/fastapi_app.py) | 101 | 0 |
| A | [tmp/flask_app.py](../tmp/flask_app.py) | 83 | 0 |
| A | [tmp/models.py](../tmp/models.py) | 40 | 0 |
| A | [tmp/verify_openapi_contract.py](../tmp/verify_openapi_contract.py) | 13 | 0 |

## Packaged runtime source comparison

All changed/new tracked files under the primary `safrs/` package are listed below. SHA-256 values describe file bytes, independently of Git object hashes. Baseline hashes use the verified 3.2.0 tag. New modules have no baseline. Other repository changes are covered above.

| Module | PyPI 3.2.0 SHA-256 | Candidate SHA-256 |
| --- | --- | --- |
| `safrs/__about__.py` | `9827afc0625020533694dcb060fdfcf5d08e3e6113ccba5790277d6b0e96bbff` | `a20482bf375d5a169c982e9baa882e61219cf44efd8e83fe0111962bc4a7cb68` |
| `safrs/__init__.py` | `df5a8df5e853fee496c699c12d043745428a6701a0b716826aa591c33d26f10a` | `98e099dd9fa871f7af3f750e0a93ae4bc523368862351d2d919c03a5dec291bd` |
| `safrs/_legacy_json.py` | `new` | `698938adc37ce76ba3d37798a8e8e039817c504b1a68b0473be3421bce3ad5ee` |
| `safrs/api_doc.py` | `53d8db67d2479b46cd7b660ae43022518d3659e0f851640a8d4ccfabdccaa94e` | `341b8679ee356b050377a41ea791cc1aa89dbc5715bdb09e063deeeb2d6b2674` |
| `safrs/api_methods.py` | `ee8d14e945ca8e809e2ca6e285b4cf5fdbc607be061ada7f7f6879e0c7f1da79` | `dfcb4f9070f50b660abcd2227e307012342769c0363db2da9cc3b4a4a37580ed` |
| `safrs/attr_parse.py` | `62d1f29a795cbcea07b35aeb075880c64a96683567b2a03abc55b66d29f854f3` | `0eac94186d8251b01ed265e298fe13b1746fbc64a02093271e3d436acc388b2d` |
| `safrs/authorization.py` | `new` | `a575bc315bc827d5280d5f31736f35315ee043fdb704c85f76270bef91d79c81` |
| `safrs/base.py` | `b48e2f557907425ff3cbd34565bfe9194027ec80915f6c1120a6acd28edbd5ab` | `28fc00857c4d9f18f0451438e1119a683647d888d454a4cb7d70e71d0209faef` |
| `safrs/config.py` | `7babc1eea24d7144c88f489d3f41a9be64857559381ddf9fee37c770b8ad426a` | `62ddb6daca886d843841a3130edf551010dd91e6d7c2d021546b6fd082d9c003` |
| `safrs/errors.py` | `bfe7f850d77f8f9504815bb67cab926d4923ce28008d3de60992c64f89d892d6` | `d809bbb20e8304cf116aa32bc9589e40a54b9ff200fd63bd1a4108431376542f` |
| `safrs/fastapi/api.py` | `08a42d8b08f9eb4ff47e532b86c6a73039246ae2b9df0f73ce5d5e090a0dd33e` | `99e146e27e9ba0101d9cf7d263f794a422fc9f503cf6cf5bc0cf0b16ad8e48f5` |
| `safrs/fastapi/authorization.py` | `new` | `44826ceeef45b864f915c79abc4b6eddaf783214f9991f264a00ed893aae5714` |
| `safrs/fastapi/relationships.py` | `a3f32e5fae63c46558d4592f0f1e87716ddea729c8cfa5c1c26bcda2f9c70d57` | `05232b39fd5499a0a2a6d0e3778978f2c4350b9987c13697355df74ee72e56f7` |
| `safrs/fastapi/schemas/examples.py` | `88c6d70e4541ccabdfcbab71eba1f55b03af838cffed0dd28fc774d8bdc5fa2b` | `9f205405882f8544fd34c1b408498f24ad39389c8a3697e135df8926da77966d` |
| `safrs/fastapi/schemas/from_sqlalchemy.py` | `cd3bb5dd99b8dcdaa778e4b7ef1aeed0a9868623e4d6b9da1f2780a1fbfd4ef2` | `2f1790d81c25cd6b4542775ce646a758bae7a96a34247cee4caf7f729ca62188` |
| `safrs/fastapi/schemas/jsonapi_primitives.py` | `3f65b1884da491ff59a2bf144f19440e685fb37d8f52e63c02efa7a4ff79fa76` | `91cea315cf3e531c3ec22df681c4f80f72f848a00f3695e677d70153fe2ffeec` |
| `safrs/fastapi/schemas/registry.py` | `58fe3f4a0b2766047e9ab184fa82dcb6791e26a72884efe15484a95ab626a8ee` | `84809dcfceb0c21f8eb9b4f8d7f7361f5eeac8344a75d853357e6fda3c69f4f0` |
| `safrs/filtering.py` | `206f1c3eceb1f74f17b19a589aac1e83db2b1a301fa71ba9116e3767de0c5c88` | `3915a4901e5e37ee716332d77fe18e53d0d1adc8623887df394b59652101870f` |
| `safrs/json_encoder.py` | `f780231e5666c6dc37db69af3ad1348b63f36f25f67a50b9d0c3444225d6eb27` | `55e54a8aa323d78618322877ca527cb706246ac791ddb5f3d844c6eef39f310d` |
| `safrs/jsonapi.py` | `6202ce35d9a83e04e13a3f2001036d1a44f88d4385b1fb41a03e93da8762267c` | `baac2118bf002889787a98ef4b5347f437957c0f8fbdd9549d817d5b4d4aa6e0` |
| `safrs/jsonapi_attr.py` | `89bc68fe016f2b259fa6c6cdf6901d06b43f20c0fa8488d91e32a159f9a0b428` | `5be5a5fad478dfc125c1d1a698ea2863b3b53fe6cbbec80a170cbf8d827cd7eb` |
| `safrs/jsonapi_context.py` | `07a562e6cc1b6cfb685889a288018dba62cfb2e29744f955d86538806bb1e445` | `e04a725db0cf1c23f89ef801ada78845d5850fa698c07cd9ec71e59ec7f6340d` |
| `safrs/jsonapi_filters.py` | `7f849c5ba51d18f095f04904109574979b382fda9447873e1b5228bf7b38feca` | `47f8845334ea5786559bedbc1df75d09814ef7d04fc529c2cfaed57e8b1c0d9c` |
| `safrs/jsonapi_formatting.py` | `148a2c9588f9fb199dbdbe9c9b92ea7f02d3790996656c0ee1e45509198ba6f5` | `e76d5183cdaea78a16b240a62bbc6cef294625d6223cd733840893acfcb01c45` |
| `safrs/model_config.py` | `67e0221953ba40def54a5a0b5f1a9403547ee627abb176acaa76a9afc3ff004c` | `876470a894cb3cdaf7ffe2c2917894033d62c929e186662942c40123a60ed313` |
| `safrs/query_count.py` | `new` | `1b00120462262b0190010d222a3318d4ae351f521aba32d025d8cf4913eba68a` |
| `safrs/relationship_read.py` | `new` | `504e2c6fadb7a7d7f97d54d497808101d7729570898a2585bc097a4966e49e79` |
| `safrs/request.py` | `8e4f332b408d6929816f0b17b842053bd4076c02f446195e294f2d917a46356c` | `d3424775fd07f2176613e22f738222afd7fe80dd2d1e661f0e90efce302d7ce9` |
| `safrs/rpc.py` | `new` | `4d71cba47c1b7bf284dc01b1f98453bd74b5076c8492eb677163515e4bb8b0ac` |
| `safrs/runtime.py` | `new` | `9b269086a23d1dbb52bd3d173d669bcf57fe69a90d202317a093686bc7cb5f38` |
| `safrs/safrs_api.py` | `a7a9a7aa8db161af667c4a2526b80e5601be02a472fdd51665ac788ebf236f80` | `db5c05d238fc5bdaf826592f3d318d08224b4f9c6ee1bacdaa06d58a6cf8f453` |
| `safrs/safrs_init.py` | `5c807a1d529d31cfc3d3938b1496d0dfd6f96e49ac6efdd1ceed23d384b2193e` | `c1f68d47dbf453552ba40fa5177aa58bf087eda3cb10c96b0dd6a787fa7e4417` |
| `safrs/safrs_types.py` | `7075f63a590119eb988072bd8bd82b7e97e186ec9e3cb675362843f608f15e5f` | `5a9e98726bdd71c92bf3bb4de4ed9e7c7174b4ae13a8f90d472971fdc97c0d25` |
| `safrs/swagger_doc.py` | `df4e712acb11eba1badbc5401bfb0ad8d236a2df6d224b4e60b04798e9fb5280` | `f894fb993b89db753ea90221f0c3ba39975a834197329f943443f911cfd0636e` |
| `safrs/tx.py` | `83e8901c91dba93b50d2058e9b10adb3f9ab3bc156199741860f9d98756cc02a` | `e4a6a1d3784c630192def2448f2ed11c632ab9dce5018c05e4f91cfd2906d474` |
| `safrs/util.py` | `120036ccbd1a3a9214cf7249e770a305009439ae36dcefa702f477218fbfa9af` | `8c770305e61d84c022358a29c3a106a9a618cf1a7b98f5e83b4f72411ae0f163` |

## All commits after 3.2.0

Newest first, including merge commits. Commit subjects are historical descriptions; final supported behavior is summarized in the release notes.

- [`fee1cdb`](https://github.com/thomaxxl/safrs/commit/fee1cdb61e1aa5bb21a6dd1148b30e2b7501b461) Read SAFRS 3.2 JSONType data with a bounded data-only decoder and keep UTF-8 writes
- [`0496dd8`](https://github.com/thomaxxl/safrs/commit/0496dd86fe550954850c6a3600e648a77dbd45de) Document 3.3.0 compatibility matrix and verified JSONType upgrade risk
- [`cc3324e`](https://github.com/thomaxxl/safrs/commit/cc3324e771d80f68ebe8d92a036578828b6fd816) Document SAFRS 3.3.0 release candidate and changes since 3.2.0
- [`1c73bff`](https://github.com/thomaxxl/safrs/commit/1c73bff3c3ed2bb39c8c4da358b9c97cd967f5c9) Lift FastAPI cap and test both FastAPI versions against both SQLAlchemy versions
- [`70c53b4`](https://github.com/thomaxxl/safrs/commit/70c53b49bc0ed0201beba93a174778eb2e2e0299) Preserve FastAPI policy resolution and generator cleanup across router and dependency changes
- [`009ce6e`](https://github.com/thomaxxl/safrs/commit/009ce6e67728b6eac70fefea7f22868073bd320e) Bound FastAPI to supported routing API and update Flask-Cors
- [`c28518d`](https://github.com/thomaxxl/safrs/commit/c28518dd6071ddd8fa52c1681ef31519e51082af) Exercise SAFRS with SQLAlchemy 2.0.48 and 2.1.10 in CI
- [`7fcfae8`](https://github.com/thomaxxl/safrs/commit/7fcfae81fbe00cfb0273892f3c639934104ca475) Support SQLAlchemy 2.1 dynamic relationships and unknown column types
- [`85d4120`](https://github.com/thomaxxl/safrs/commit/85d4120c6bd4947050a10a94f30fa68a05a72009) Bump SAFRS version to 3.3.0
- [`4d9a00c`](https://github.com/thomaxxl/safrs/commit/4d9a00c6eca782f8f81717bfc884823efc8f31ba) Reject missing or changed resource PATCH linkage before writing attributes on both adapters
- [`aedcc9b`](https://github.com/thomaxxl/safrs/commit/aedcc9b31c67fc0b426e41641f37258a00e0fbf6) Keep numbered pagination on the first page and preserve valid limits for nonpositive inputs
- [`25763b7`](https://github.com/thomaxxl/safrs/commit/25763b75ca524fbff049dcbe22fd3ece73a40b7c) Add fuzz profiles, stateful HTTP campaigns and backend parity checks
- [`9119cfc`](https://github.com/thomaxxl/safrs/commit/9119cfcaca234e358752681314ecbbb943a07acd) Fuzz Flask and FastAPI HTTP query handling and nested JSON:API responses
- [`e0def0a`](https://github.com/thomaxxl/safrs/commit/e0def0abda6ccb6b2a13290d963bd63d86864241) Audit Flask and FastAPI against selected JSON:API 1.2 draft rules
- [`a53a981`](https://github.com/thomaxxl/safrs/commit/a53a981d78c2a0681152c8bb8108244c2cd4f2a8) Keep Flask request pagination numeric on malformed input and verify HTTP fallback on both adapters
- [`bc43b1a`](https://github.com/thomaxxl/safrs/commit/bc43b1ad48a02f48461fc245fc409dfa877f680a) Exercise nested documents, serialization, paging and transaction state in isolated fuzz suite
- [`2009072`](https://github.com/thomaxxl/safrs/commit/20090722cda99b31fcc9e324284643df1221c354) Page nested to-many includes per parent and keep navigation on relationship URLs
- [`a2e9e80`](https://github.com/thomaxxl/safrs/commit/a2e9e8047aff3b0fc3daa58cda8396ef32dc3c67) Keep sibling Swagger properties when mapping floats and unsupported examples
- [`d1860e7`](https://github.com/thomaxxl/safrs/commit/d1860e754a3f78288881fa0740c33b594bd5c4ca) Honor named relationship page numbers and sizes in Flask request helpers
- [`a78cb31`](https://github.com/thomaxxl/safrs/commit/a78cb3119960fe2d9455aeb0f202d08f560c1f21) Cover adapter, request and schema edge cases and isolate Hypothesis properties
- [`2ffbb4e`](https://github.com/thomaxxl/safrs/commit/2ffbb4e425936d30b3ded635fe08e77c878079f3) Align Flask Swagger RPC defaults with trailing positional parameters
- [`aa389c1`](https://github.com/thomaxxl/safrs/commit/aa389c1173b0ccf71a50cd9cdb154ac9271d8831) Exercise authorization boundaries across adapters and document Swagger RPC default mismatch
- [`c41d53b`](https://github.com/thomaxxl/safrs/commit/c41d53b0ba42cdbc01f76ac13377cadc1de500f1) Point Flask create responses to instances and reject POST on to-one links
- [`32a8e55`](https://github.com/thomaxxl/safrs/commit/32a8e554a0ef212cbd608c7fcb72ee3339e8522a) Document named Flask GET RPC arguments without exposing defaults or mutating shared metadata
- [`a719dee`](https://github.com/thomaxxl/safrs/commit/a719dee6ba54e2952cd7d8f1ce0ec3b70fcc58ca) Assert redacted validation, RPC and debug diagnostics while preserving exception causes
- [`3a5ec90`](https://github.com/thomaxxl/safrs/commit/3a5ec90c7aaff0b8b30adfa51e227bf115ade7d1) Rehearse merging T14 scoped count plans into FastAPI request sessions
- [`4a639df`](https://github.com/thomaxxl/safrs/commit/4a639df5790aef906077e816bfd34d8af1e9c119) Exercise a real LogicBank rejection in an isolated optional SQLite fixture
- [`f300532`](https://github.com/thomaxxl/safrs/commit/f30053234df850f890cd656f5ffbc4be91cd2dc0) Bind optional FastAPI session factories to the request across ORM and transaction paths
- [`53a05f6`](https://github.com/thomaxxl/safrs/commit/53a05f6460ca1aa5c2010fa5842688fb86e9dd6b) Finalize FastAPI writes before success and preserve related page scope and totals
- [`ed7028d`](https://github.com/thomaxxl/safrs/commit/ed7028d3be3cb32944f3a8f4100e807875afeb67) Avoid sorting scoped pagination count queries
- [`8cfce4c`](https://github.com/thomaxxl/safrs/commit/8cfce4cc744ea408bd7f19a18ef87d128035dc53) Batch relationship reads and add configurable include loaders
- [`5edd55f`](https://github.com/thomaxxl/safrs/commit/5edd55f94dd490f2084bef3a54b6d98753452536) Reduce expression proxy allocation during serialization
- [`4cc0bb3`](https://github.com/thomaxxl/safrs/commit/4cc0bb3f09bff701fbc85cf0fd29b7b1ae1805f3) Avoid redundant counts for dynamic relationship includes
- [`cc8419a`](https://github.com/thomaxxl/safrs/commit/cc8419a3634134d33f3520d86d9d8a2db057649a) Reject malformed and unauthorized filters
- [`c706237`](https://github.com/thomaxxl/safrs/commit/c70623772bc710a57c16af549303bad6917d9b4e) Merge synchronous performance telemetry and include-loading fix
- [`aa9e8d3`](https://github.com/thomaxxl/safrs/commit/aa9e8d320b0bb26b182ee35e5436dacb0d2c7a83) Add lightweight SQL authorization registry
- [`172a8fc`](https://github.com/thomaxxl/safrs/commit/172a8fca0f1eae822fbcb1e23d7bb58f9005acee) Restore eager loading for includes and add performance telemetry
- [`82f8601`](https://github.com/thomaxxl/safrs/commit/82f86017fdb837d8366e6c5324b8218907646e11) Harden authorization and request security boundaries
- [`4ed9102`](https://github.com/thomaxxl/safrs/commit/4ed9102f004a4b2fd931e638c8b00ab766d83439) Separate FastAPI operation and resource authorization from route dependencies
- [`1da2b21`](https://github.com/thomaxxl/safrs/commit/1da2b21178807494aa5313e2e2d9a866af0fa85b) Authorize target rows loaded by relationships, includes and cascades (SEC-02)
- [`f01fa36`](https://github.com/thomaxxl/safrs/commit/f01fa36402f781b4e38c0200fd4d3752a6a0b3bd) Protect docs routes and keep schema examples out of live data (SEC-06)
- [`e98dbfa`](https://github.com/thomaxxl/safrs/commit/e98dbfa460ce224ebe319c6dd3a90ef27195e7a8) Enforce read authorization on FastAPI responses
- [`4154a5d`](https://github.com/thomaxxl/safrs/commit/4154a5d31119266fb4857fe3493279b136aa84b9) Move security TODO to workspace root
- [`1487cdf`](https://github.com/thomaxxl/safrs/commit/1487cdf8a9dd08a2696fcb5f4bb424caa95e5af8) Document remaining security work
- [`069cdb4`](https://github.com/thomaxxl/safrs/commit/069cdb4a87c6ea80b69a0e13523e8a6724a6a4f4) Enforce read permissions across filters
- [`03dd0e6`](https://github.com/thomaxxl/safrs/commit/03dd0e647af5e574474884db8837d7e6f569b786) Harden authorization and request boundaries
- [`f730b4b`](https://github.com/thomaxxl/safrs/commit/f730b4b3bab33c87e3e727b6b62052c372bc0f36) Authorize POST upsert updates
- [`8746a05`](https://github.com/thomaxxl/safrs/commit/8746a0556288a925ed4a7c212f8bbb6d604dbdfe) Enforce Flask authorization across relationships
- [`7614b5b`](https://github.com/thomaxxl/safrs/commit/7614b5b6c40618c5d1c25de5072cd4a584567678) Test Flask relationship authorization propagation
- [`2a0e007`](https://github.com/thomaxxl/safrs/commit/2a0e007b1b924dc620324ccfe20fb5a373daeb73) Preserve JSON API write contracts
- [`7c2114f`](https://github.com/thomaxxl/safrs/commit/7c2114f0cd6d1413992b0d0afa7e5ea4d5c7e6f4) Enforce write and relationship authorization
- [`495974a`](https://github.com/thomaxxl/safrs/commit/495974a5fe9b3fcd23f24c7f11883537ce9f7e2c) Merge pull request #198 from thomaxxl/feat/remove-fastapi-model-decorators
- [`9f02941`](https://github.com/thomaxxl/safrs/commit/9f0294194b47311f7c1a038bfe9232979c30bffa) Use native FastAPI dependencies for authorization
- [`36eedbe`](https://github.com/thomaxxl/safrs/commit/36eedbe2c80c0d7b8853e983c9315e7336dd8ffa) Merge pull request #197 from thomaxxl/fix/strict-temporal-validation-20260718
- [`c6a1bf6`](https://github.com/thomaxxl/safrs/commit/c6a1bf683834660f2ed105c6e9dcad6bc2aaee06) Eliminate demo npm security vulnerabilities
- [`4435e55`](https://github.com/thomaxxl/safrs/commit/4435e551d436a03e571e4b8efd62d19848ced806) Cover FastAPI tag and Swagger UI metadata
- [`6679186`](https://github.com/thomaxxl/safrs/commit/6679186e696be1c9805013f44fea9ba8151e079b) Map configured FastAPI validation exceptions
- [`e10507c`](https://github.com/thomaxxl/safrs/commit/e10507cc44b8a41302bbf23e44558a78e9e4e508) Speed up FastAPI demo development startup
- [`fa760e3`](https://github.com/thomaxxl/safrs/commit/fa760e39ce31520a0ddc8ba3afd3252ab5b54415) Unify FastAPI attribute parsing with SAFRS
- [`7a5072a`](https://github.com/thomaxxl/safrs/commit/7a5072a5ffdc979247127b40f312b03604c67594) Expand helper edge-case test coverage
- [`5baf33f`](https://github.com/thomaxxl/safrs/commit/5baf33f06b915dff05e0a8dbea0975516b389301) Cover API docs and stateless base behavior
- [`7a2ab49`](https://github.com/thomaxxl/safrs/commit/7a2ab49c439006df92b7bf63339ef93c86b453f1) Expand temporal parser test coverage
- [`1551ce2`](https://github.com/thomaxxl/safrs/commit/1551ce29cc8994f4a17d49b960a80d31f1b0c744) Reject invalid temporal attribute values
- [`70cfce8`](https://github.com/thomaxxl/safrs/commit/70cfce8b42921060f2d8473b47fad0f669d9c842) Share collection filtering with Flask path
- [`f697d3b`](https://github.com/thomaxxl/safrs/commit/f697d3bc4ac82bca1a6e88e24cd852a83eed0225) Harden RPC arg validation
- [`e46ab06`](https://github.com/thomaxxl/safrs/commit/e46ab06335ebb28e7e42d95751cec19b9a3223eb) Merge pull request #178 from thomaxxl/codex/jsonapi-attr-hardening-20260314
- [`e82ad02`](https://github.com/thomaxxl/safrs/commit/e82ad02420c31e4264e84041b9541f0eabeed86f) Normalize RPC metadata helpers
- [`620e0d2`](https://github.com/thomaxxl/safrs/commit/620e0d2563becf7498001ca95d8c6378fbf745ed) Merge pull request #177 from thomaxxl/codex/jsonapi-attr-hardening-20260314
- [`82f053e`](https://github.com/thomaxxl/safrs/commit/82f053ef7bcf09984f3be4b6c1db8af23b6203d2) Refactor FastAPI RPC handler warnings
- [`4f6d96c`](https://github.com/thomaxxl/safrs/commit/4f6d96c896742120a0f1460614f09a86b65fd278) Align jsonapi_rpc parsing and docs
- [`3d9b00c`](https://github.com/thomaxxl/safrs/commit/3d9b00c79a7512e1b36241f026a0bf914273bbd3) Merge pull request #175 from thomaxxl/codex/jsonapi-attr-hardening-20260314
- [`aba5080`](https://github.com/thomaxxl/safrs/commit/aba5080ab22ae5e734e2ab982abd8af80025ba29) Avoid eager descriptor lookup during RPC docs
- [`8ed06b5`](https://github.com/thomaxxl/safrs/commit/8ed06b524824b1acf7599eb85fdec5f55a5d4694) Merge pull request #174 from thomaxxl/codex/jsonapi-attr-hardening-20260314
- [`f53e1b8`](https://github.com/thomaxxl/safrs/commit/f53e1b811e08e4c567cbce8585ca236a61b22fc1) Harden jsonapi_attr behavior and docs
- [`4b2cb85`](https://github.com/thomaxxl/safrs/commit/4b2cb855dae2513a84e9681ff35667415f685c64) Merge pull request #173 from thomaxxl/codex/jsonapi-attr-hardening-20260314
- [`1847174`](https://github.com/thomaxxl/safrs/commit/18471743fdc20193c5383855008d29a270311491) Document FastAPI JSONAPI error details
- [`83a0b77`](https://github.com/thomaxxl/safrs/commit/83a0b7753e9c9f8cd759134413d23beaeccdd754) Split FastAPI request relationship schemas
- [`d9fca5c`](https://github.com/thomaxxl/safrs/commit/d9fca5c0a867c35c24bba44092f149a380474dd0) Type included resources in FastAPI schemas
- [`81a3c8a`](https://github.com/thomaxxl/safrs/commit/81a3c8a30cbf9492b2cd02f1c43b7a3bfb5da9dc) Tighten FastAPI JSONAPI schema primitives
- [`b155c7e`](https://github.com/thomaxxl/safrs/commit/b155c7e2bedb2f795e51637fdb3e8c100cb22c0d) Document jsonapi attr behavior
- [`6d362f4`](https://github.com/thomaxxl/safrs/commit/6d362f462ecf306e01984d333492207c3dcfdcd9) Infer jsonapi attr types from swagger metadata
- [`ef65fb5`](https://github.com/thomaxxl/safrs/commit/ef65fb5f4dc3f5fba64fbad6ecf764d3abb35200) Document writable jsonapi attrs in FastAPI schemas
- [`0d320a9`](https://github.com/thomaxxl/safrs/commit/0d320a9b37329a10b82a9c70f6d16ad3d07f31f6) Harden jsonapi attrs and restore tmp contract apps
- [`0ada343`](https://github.com/thomaxxl/safrs/commit/0ada343349e3c46cf9dff7f675f770507d7fb9a6) demo: print nginx success status after process startup
- [`ebd9a6b`](https://github.com/thomaxxl/safrs/commit/ebd9a6be3f10d09a96e9a3308d79f67f547ca16e) demo: install git in docker_fastapi_demo image
- [`58650b6`](https://github.com/thomaxxl/safrs/commit/58650b6294b7c47f9e29bbfe2afb96288b6a2fe7) demo: fix github client install so vite resolves package entry
- [`0560011`](https://github.com/thomaxxl/safrs/commit/05600118996629bd2f59a0a66120a3d3fb277e4b) Merge pull request #172 from thomaxxl/feat/docker-fastapi-demo-github-client
- [`495f04d`](https://github.com/thomaxxl/safrs/commit/495f04ddd4e6f1bf25493545586a0a1d5dcd516b) demo: fetch safrs-jsonapi-client from github by default
- [`f5b595b`](https://github.com/thomaxxl/safrs/commit/f5b595b32b5b32ec4139abb40db3b8d5fab2190b) rm link
- [`ca93908`](https://github.com/thomaxxl/safrs/commit/ca93908abc1c52602312cef61321fe6e634df1f3) add demo link

## Reproduce the repository comparison

```sh
git diff --stat 3.2.0 fee1cdb61e1aa5bb21a6dd1148b30e2b7501b461 -- . ':(exclude)RELEASE_NOTES.md' ':(exclude)docs/changes-3.2.0-to-3.3.0.md'
git diff --name-status 3.2.0 fee1cdb61e1aa5bb21a6dd1148b30e2b7501b461
git diff 3.2.0 fee1cdb61e1aa5bb21a6dd1148b30e2b7501b461
git log --oneline 3.2.0..fee1cdb61e1aa5bb21a6dd1148b30e2b7501b461
```
