# Changes from SAFRS 3.2.0 to 3.3.0

This comparison covers **124 commits** between the [3.2.0](https://github.com/thomaxxl/safrs/tree/0c2af4af9d29af9b59e8f1739c529e95a27fb766) and [3.3.0](https://github.com/thomaxxl/safrs/tree/15beff88b534e4c40442eb95a1ce5d691dbf259e) tags. The file totals exclude the release notes and this inventory.

See the [release notes](../RELEASE_NOTES.md) for behavior, installation and migration guidance.

## Published packages

The wheels and source archives match the SHA-256 digests on PyPI for [3.2.0](https://pypi.org/project/safrs/3.2.0/#files) and [3.3.0](https://pypi.org/project/safrs/3.3.0/#files). All 38 Python modules in the 3.2.0 wheel and all 46 in the 3.3.0 wheel match their respective source archives and Git tags byte for byte. Of 46 tracked files shared with the 3.2.0 source distribution, only `setup.cfg` differed because the distribution added generated `egg_info` settings. The comparison uses the tag for repository files such as examples, tests and documentation.

| PyPI artifact | SHA-256 |
| --- | --- |
| `safrs-3.2.0-py3-none-any.whl` | `ab0b9e52534b40c6b4617d05a7a362695a536843c4b9f6597dd6547bbd25736e` |
| `safrs-3.2.0.tar.gz` | `19cdce80fd0abc17320b313ba61721c0e3591b56aa16ff424efbb1f3bc43f73c` |
| `safrs-3.3.0-py3-none-any.whl` | `1684dc915664882bb58028fa41ea7603206411fbb2e22b922388e0822716013d` |
| `safrs-3.3.0.tar.gz` | `cb15a04cb57e358004c9be14406a89bdcf2dd8974a67d764cd16eb6fba273e68` |

## Every tracked file changed

Git reports 276 paths, with 107 added, 89 modified and 80 removed. The diff contains 27,916 added lines and 35,665 deleted lines. A dash in a line count marks binary content. Permissions appear where the mode changed. Removed paths link to the 3.2.0 tree.

| Change | File | Added lines | Deleted lines |
| --- | --- | ---: | ---: |
| Added | [`.agents/skills/safrs-api-design`](../.agents/skills/safrs-api-design) | 1 | 0 |
| Modified (100755 → 100644) | [`.codacy.yml`](../.codacy.yml) | 5 | 11 |
| Modified | [`.gitattributes`](../.gitattributes) | 3 | 4 |
| Modified | [`.github/workflows/codeql-analysis.yml`](../.github/workflows/codeql-analysis.yml) | 17 | 46 |
| Added | [`.github/workflows/frontend.yml`](../.github/workflows/frontend.yml) | 40 | 0 |
| Modified | [`.github/workflows/python-app.yml`](../.github/workflows/python-app.yml) | 110 | 21 |
| Modified | [`.gitignore`](../.gitignore) | 4 | 1 |
| Modified (100755 → 100644) | [`LICENSE`](../LICENSE) | 0 | 0 |
| Modified | [`MANIFEST.in`](../MANIFEST.in) | 0 | 1 |
| Modified (100755 → 100644) | [`README.md`](../README.md) | 76 | 34 |
| Removed | [`README.rst`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/README.rst) | 0 | 49 |
| Modified (100755 → 100644) | [`SECURITY.md`](../SECURITY.md) | 0 | 0 |
| Modified | [`docs/ExposeDB.md`](../docs/ExposeDB.md) | 7 | 127 |
| Modified (100755 → 100644) | [`docs/Readme.md`](../docs/Readme.md) | 17 | 1 |
| Removed | [`docs/_build/doctrees/environment.pickle`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/doctrees/environment.pickle) | - | - |
| Removed | [`docs/_build/doctrees/index.doctree`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/doctrees/index.doctree) | - | - |
| Removed | [`docs/_build/html/.buildinfo`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/.buildinfo) | 0 | 4 |
| Removed | [`docs/_build/html/_sources/index.txt`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_sources/index.txt) | 0 | 22 |
| Removed | [`docs/_build/html/_static/ajax-loader.gif`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/ajax-loader.gif) | - | - |
| Removed | [`docs/_build/html/_static/basic.css`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/basic.css) | 0 | 648 |
| Removed | [`docs/_build/html/_static/comment-bright.png`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/comment-bright.png) | - | - |
| Removed | [`docs/_build/html/_static/comment-close.png`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/comment-close.png) | - | - |
| Removed | [`docs/_build/html/_static/comment.png`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/comment.png) | - | - |
| Removed | [`docs/_build/html/_static/default.css`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/default.css) | 0 | 1 |
| Removed | [`docs/_build/html/_static/doctools.js`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/doctools.js) | 0 | 311 |
| Removed | [`docs/_build/html/_static/down-pressed.png`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/down-pressed.png) | - | - |
| Removed | [`docs/_build/html/_static/down.png`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/down.png) | - | - |
| Removed | [`docs/_build/html/_static/file.png`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/file.png) | - | - |
| Removed | [`docs/_build/html/_static/jquery.js`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/jquery.js) | 0 | 10253 |
| Removed | [`docs/_build/html/_static/minus.png`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/minus.png) | - | - |
| Removed | [`docs/_build/html/_static/plus.png`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/plus.png) | - | - |
| Removed | [`docs/_build/html/_static/pygments.css`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/pygments.css) | 0 | 69 |
| Removed | [`docs/_build/html/_static/searchtools.js`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/searchtools.js) | 0 | 761 |
| Removed | [`docs/_build/html/_static/sidebar.js`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/sidebar.js) | 0 | 159 |
| Removed | [`docs/_build/html/_static/underscore.js`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/underscore.js) | 0 | 1548 |
| Removed | [`docs/_build/html/_static/up-pressed.png`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/up-pressed.png) | - | - |
| Removed | [`docs/_build/html/_static/up.png`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/up.png) | - | - |
| Removed | [`docs/_build/html/_static/websupport.js`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/_static/websupport.js) | 0 | 808 |
| Removed | [`docs/_build/html/genindex.html`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/genindex.html) | 0 | 216 |
| Removed | [`docs/_build/html/index.html`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/index.html) | 0 | 126 |
| Removed | [`docs/_build/html/objects.inv`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/objects.inv) | 0 | 7 |
| Removed | [`docs/_build/html/search.html`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/search.html) | 0 | 104 |
| Removed | [`docs/_build/html/searchindex.js`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/_build/html/searchindex.js) | 0 | 1 |
| Modified | [`docs/api_methods.rst`](../docs/api_methods.rst) | 44 | 3 |
| Added | [`docs/authorization-registry.md`](../docs/authorization-registry.md) | 150 | 0 |
| Modified | [`docs/conf.py`](../docs/conf.py) | 8 | 245 |
| Removed | [`docs/db.rst`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/docs/db.rst) | 0 | 3 |
| Added | [`docs/fastapi-parity.md`](../docs/fastapi-parity.md) | 37 | 0 |
| Added | [`docs/fastapi-security.md`](../docs/fastapi-security.md) | 197 | 0 |
| Modified | [`docs/filtering.md`](../docs/filtering.md) | 28 | 3 |
| Modified (100755 → 100644) | [`docs/images/employees1.PNG`](../docs/images/employees1.PNG) | - | - |
| Modified (100755 → 100644) | [`docs/images/employees2.PNG`](../docs/images/employees2.PNG) | - | - |
| Modified (100755 → 100644) | [`docs/images/rel_include.PNG`](../docs/images/rel_include.PNG) | - | - |
| Modified (100755 → 100644) | [`docs/images/sakila.png`](../docs/images/sakila.png) | - | - |
| Modified | [`docs/index.rst`](../docs/index.rst) | 4 | 18 |
| Added | [`docs/performance.md`](../docs/performance.md) | 389 | 0 |
| Modified | [`docs/safrs.rst`](../docs/safrs.rst) | 52 | 5 |
| Added | [`docs/security-hardening.md`](../docs/security-hardening.md) | 62 | 0 |
| Modified | [`examples/README.md`](../examples/README.md) | 21 | 16 |
| Modified | [`examples/authentication/demo_jwt.py`](../examples/authentication/demo_jwt.py) | 2 | 2 |
| Modified | [`examples/demo_fastapi.py`](../examples/demo_fastapi.py) | 3 | 2 |
| Modified | [`examples/demo_pythonanywhere_com.py`](../examples/demo_pythonanywhere_com.py) | 2 | 0 |
| Removed | [`examples/docker_fastapi_demo/.dockerignore`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/.dockerignore) | 0 | 6 |
| Modified | [`examples/docker_fastapi_demo/Dockerfile`](../examples/docker_fastapi_demo/Dockerfile) | 28 | 19 |
| Added | [`examples/docker_fastapi_demo/Dockerfile.dockerignore`](../examples/docker_fastapi_demo/Dockerfile.dockerignore) | 27 | 0 |
| Modified | [`examples/docker_fastapi_demo/README.md`](../examples/docker_fastapi_demo/README.md) | 49 | 97 |
| Modified | [`examples/docker_fastapi_demo/backend/README.md`](../examples/docker_fastapi_demo/backend/README.md) | 18 | 56 |
| Modified | [`examples/docker_fastapi_demo/backend/requirements.txt`](../examples/docker_fastapi_demo/backend/requirements.txt) | 2 | 9 |
| Modified | [`examples/docker_fastapi_demo/backend/src/northwind_backend/db.py`](../examples/docker_fastapi_demo/backend/src/northwind_backend/db.py) | 0 | 2 |
| Modified | [`examples/docker_fastapi_demo/backend/src/northwind_backend/fastapi_app.py`](../examples/docker_fastapi_demo/backend/src/northwind_backend/fastapi_app.py) | 7 | 9 |
| Modified | [`examples/docker_fastapi_demo/docker-compose.dev.yml`](../examples/docker_fastapi_demo/docker-compose.dev.yml) | 1 | 0 |
| Modified | [`examples/docker_fastapi_demo/docker-compose.yml`](../examples/docker_fastapi_demo/docker-compose.yml) | 4 | 3 |
| Modified | [`examples/docker_fastapi_demo/entrypoint.sh`](../examples/docker_fastapi_demo/entrypoint.sh) | 41 | 11 |
| Modified | [`examples/docker_fastapi_demo/examples/_shared_fastapi.py`](../examples/docker_fastapi_demo/examples/_shared_fastapi.py) | 9 | 9 |
| Modified | [`examples/docker_fastapi_demo/examples/authentication/demo_jwt.py`](../examples/docker_fastapi_demo/examples/authentication/demo_jwt.py) | 15 | 16 |
| Modified | [`examples/docker_fastapi_demo/examples/mini_examples/ex06_filtering.py`](../examples/docker_fastapi_demo/examples/mini_examples/ex06_filtering.py) | 2 | 1 |
| Modified | [`examples/docker_fastapi_demo/frontend/README.md`](../examples/docker_fastapi_demo/frontend/README.md) | 17 | 85 |
| Modified | [`examples/docker_fastapi_demo/frontend/package-lock.json`](../examples/docker_fastapi_demo/frontend/package-lock.json) | 841 | 1333 |
| Modified | [`examples/docker_fastapi_demo/frontend/package.json`](../examples/docker_fastapi_demo/frontend/package.json) | 13 | 4 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs-jsonapi-client/old_refs/simple-spa`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs-jsonapi-client/old_refs/simple-spa) | 0 | 1 |
| Modified | [`examples/docker_fastapi_demo/vendor/safrs-jsonapi-client/package-lock.json`](../examples/docker_fastapi_demo/vendor/safrs-jsonapi-client/package-lock.json) | 20 | 4818 |
| Modified | [`examples/docker_fastapi_demo/vendor/safrs-jsonapi-client/package.json`](../examples/docker_fastapi_demo/vendor/safrs-jsonapi-client/package.json) | 1 | 1 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/LICENSE`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/LICENSE) | 0 | 674 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/MANIFEST.in`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/MANIFEST.in) | 0 | 5 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/README.md`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/README.md) | 0 | 391 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/README.rst`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/README.rst) | 0 | 34 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/pyproject.toml`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/pyproject.toml) | 0 | 57 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/requirements.txt`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/requirements.txt) | 0 | 25 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/Readme.md`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/Readme.md) | 0 | 66 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/__about__.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/__about__.py) | 0 | 2 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/__init__.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/__init__.py) | 0 | 50 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/_safrs_relationship.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/_safrs_relationship.py) | 0 | 67 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/api_methods.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/api_methods.py) | 0 | 129 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/attr_parse.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/attr_parse.py) | 0 | 93 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/base.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/base.py) | 0 | 1635 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/config.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/config.py) | 0 | 103 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/errors.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/errors.py) | 0 | 223 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/__init__.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/__init__.py) | 0 | 7 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/api.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/api.py) | 0 | 2614 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/openapi/__init__.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/openapi/__init__.py) | 0 | 12 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/openapi/diff.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/openapi/diff.py) | 0 | 121 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/openapi/normalize.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/openapi/normalize.py) | 0 | 239 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/relationships.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/relationships.py) | 0 | 66 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/responses.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/responses.py) | 0 | 15 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/schemas/__init__.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/schemas/__init__.py) | 0 | 5 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/schemas/examples.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/schemas/examples.py) | 0 | 75 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/schemas/from_sqlalchemy.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/schemas/from_sqlalchemy.py) | 0 | 84 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/schemas/jsonapi_primitives.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/schemas/jsonapi_primitives.py) | 0 | 57 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/schemas/registry.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/fastapi/schemas/registry.py) | 0 | 250 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/jabase.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/jabase.py) | 0 | 69 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/json_encoder.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/json_encoder.py) | 0 | 172 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/jsonapi.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/jsonapi.py) | 0 | 1161 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/jsonapi_attr.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/jsonapi_attr.py) | 0 | 59 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/jsonapi_context.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/jsonapi_context.py) | 0 | 194 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/jsonapi_filters.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/jsonapi_filters.py) | 0 | 180 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/jsonapi_formatting.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/jsonapi_formatting.py) | 0 | 275 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/model_config.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/model_config.py) | 0 | 48 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/request.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/request.py) | 0 | 170 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/response.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/response.py) | 0 | 14 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/safrs_api.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/safrs_api.py) | 0 | 846 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/safrs_init.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/safrs_init.py) | 0 | 231 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/safrs_types.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/safrs_types.py) | 0 | 278 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/swagger_doc.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/swagger_doc.py) | 0 | 945 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/tx.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/tx.py) | 0 | 162 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/safrs/util.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/safrs/util.py) | 0 | 48 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/setup.cfg`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/setup.cfg) | 0 | 16 |
| Removed | [`examples/docker_fastapi_demo/vendor/safrs/setup.py`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/examples/docker_fastapi_demo/vendor/safrs/setup.py) | 0 | 50 |
| Modified | [`examples/docker_sqlite_demo/Dockerfile`](../examples/docker_sqlite_demo/Dockerfile) | 0 | 1 |
| Modified | [`examples/docker_sqlite_demo/demo_app.py`](../examples/docker_sqlite_demo/demo_app.py) | 2 | 1 |
| Modified (100755 → 100644) | [`examples/mini_examples/custom_swagger.json`](../examples/mini_examples/custom_swagger.json) | 0 | 0 |
| Modified | [`examples/mini_examples/ex08_rpc.py`](../examples/mini_examples/ex08_rpc.py) | 40 | 16 |
| Added | [`examples/mini_examples/ex17_authorization_registry.py`](../examples/mini_examples/ex17_authorization_registry.py) | 69 | 0 |
| Modified | [`examples/mini_fastapi_app.py`](../examples/mini_fastapi_app.py) | 1 | 1 |
| Removed | [`expose_existing/Readme.md`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/expose_existing/Readme.md) | 0 | 3 |
| Added | [`fuzz/BUGS.md`](../fuzz/BUGS.md) | 55 | 0 |
| Added | [`fuzz/README.md`](../fuzz/README.md) | 41 | 0 |
| Added | [`fuzz/campaign.py`](../fuzz/campaign.py) | 217 | 0 |
| Added | [`fuzz/conftest.py`](../fuzz/conftest.py) | 15 | 0 |
| Added | [`fuzz/http_properties.py`](../fuzz/http_properties.py) | 279 | 0 |
| Added | [`fuzz/properties.py`](../fuzz/properties.py) | 222 | 0 |
| Modified (100755 → 100644) | [`pyproject.toml`](../pyproject.toml) | 50 | 36 |
| Modified (100755 → 100644) | [`requirements.txt`](../requirements.txt) | 3 | 26 |
| Modified (100755 → 100644) | [`safrs/Readme.md`](../safrs/Readme.md) | 17 | 66 |
| Modified (100755 → 100644) | [`safrs/__about__.py`](../safrs/__about__.py) | 2 | 2 |
| Modified (100755 → 100644) | [`safrs/__init__.py`](../safrs/__init__.py) | 8 | 0 |
| Added | [`safrs/_legacy_json.py`](../safrs/_legacy_json.py) | 132 | 0 |
| Modified (100755 → 100644) | [`safrs/_safrs_relationship.py`](../safrs/_safrs_relationship.py) | 0 | 0 |
| Modified | [`safrs/api_doc.py`](../safrs/api_doc.py) | 67 | 4 |
| Modified (100755 → 100644) | [`safrs/api_methods.py`](../safrs/api_methods.py) | 47 | 19 |
| Modified (100755 → 100644) | [`safrs/attr_parse.py`](../safrs/attr_parse.py) | 26 | 27 |
| Added | [`safrs/authorization.py`](../safrs/authorization.py) | 1137 | 0 |
| Modified (100755 → 100644) | [`safrs/base.py`](../safrs/base.py) | 1128 | 129 |
| Modified (100755 → 100644) | [`safrs/config.py`](../safrs/config.py) | 33 | 6 |
| Modified (100755 → 100644) | [`safrs/errors.py`](../safrs/errors.py) | 15 | 40 |
| Modified | [`safrs/fastapi/__init__.py`](../safrs/fastapi/__init__.py) | 8 | 1 |
| Modified | [`safrs/fastapi/api.py`](../safrs/fastapi/api.py) | 1307 | 433 |
| Added | [`safrs/fastapi/authorization.py`](../safrs/fastapi/authorization.py) | 179 | 0 |
| Modified | [`safrs/fastapi/relationships.py`](../safrs/fastapi/relationships.py) | 12 | 2 |
| Modified | [`safrs/fastapi/schemas/examples.py`](../safrs/fastapi/schemas/examples.py) | 34 | 5 |
| Modified | [`safrs/fastapi/schemas/from_sqlalchemy.py`](../safrs/fastapi/schemas/from_sqlalchemy.py) | 72 | 18 |
| Modified | [`safrs/fastapi/schemas/jsonapi_primitives.py`](../safrs/fastapi/schemas/jsonapi_primitives.py) | 16 | 2 |
| Modified | [`safrs/fastapi/schemas/registry.py`](../safrs/fastapi/schemas/registry.py) | 74 | 21 |
| Modified | [`safrs/filtering.py`](../safrs/filtering.py) | 342 | 38 |
| Modified (100755 → 100644) | [`safrs/jabase.py`](../safrs/jabase.py) | 0 | 0 |
| Modified (100755 → 100644) | [`safrs/json_encoder.py`](../safrs/json_encoder.py) | 4 | 1 |
| Modified (100755 → 100644) | [`safrs/jsonapi.py`](../safrs/jsonapi.py) | 337 | 124 |
| Modified (100755 → 100644) | [`safrs/jsonapi_attr.py`](../safrs/jsonapi_attr.py) | 71 | 6 |
| Modified | [`safrs/jsonapi_context.py`](../safrs/jsonapi_context.py) | 42 | 18 |
| Modified (100755 → 100644) | [`safrs/jsonapi_filters.py`](../safrs/jsonapi_filters.py) | 159 | 46 |
| Modified (100755 → 100644) | [`safrs/jsonapi_formatting.py`](../safrs/jsonapi_formatting.py) | 69 | 42 |
| Added | [`safrs/jsonapi_protocol.py`](../safrs/jsonapi_protocol.py) | 54 | 0 |
| Modified | [`safrs/model_config.py`](../safrs/model_config.py) | 2 | 0 |
| Added | [`safrs/query_count.py`](../safrs/query_count.py) | 56 | 0 |
| Added | [`safrs/relationship_read.py`](../safrs/relationship_read.py) | 257 | 0 |
| Modified (100755 → 100644) | [`safrs/request.py`](../safrs/request.py) | 63 | 23 |
| Modified (100755 → 100644) | [`safrs/response.py`](../safrs/response.py) | 0 | 0 |
| Added | [`safrs/rpc.py`](../safrs/rpc.py) | 154 | 0 |
| Added | [`safrs/runtime.py`](../safrs/runtime.py) | 46 | 0 |
| Modified (100755 → 100644) | [`safrs/safrs_api.py`](../safrs/safrs_api.py) | 298 | 52 |
| Modified (100755 → 100644) | [`safrs/safrs_init.py`](../safrs/safrs_init.py) | 102 | 6 |
| Modified (100755 → 100644) | [`safrs/safrs_types.py`](../safrs/safrs_types.py) | 65 | 34 |
| Modified (100755 → 100644) | [`safrs/swagger_doc.py`](../safrs/swagger_doc.py) | 116 | 154 |
| Modified | [`safrs/tx.py`](../safrs/tx.py) | 42 | 4 |
| Modified (100755 → 100644) | [`safrs/util.py`](../safrs/util.py) | 10 | 0 |
| Added | [`safrs_playbook/AGENTS.md`](../safrs_playbook/AGENTS.md) | 8 | 0 |
| Added | [`safrs_playbook/README.md`](../safrs_playbook/README.md) | 32 | 0 |
| Added | [`safrs_playbook/docs/admin-yaml.md`](../safrs_playbook/docs/admin-yaml.md) | 31 | 0 |
| Added | [`safrs_playbook/docs/backend.md`](../safrs_playbook/docs/backend.md) | 26 | 0 |
| Added | [`safrs_playbook/docs/errors.md`](../safrs_playbook/docs/errors.md) | 58 | 0 |
| Added | [`safrs_playbook/docs/extensions.md`](../safrs_playbook/docs/extensions.md) | 28 | 0 |
| Added | [`safrs_playbook/docs/frontend.md`](../safrs_playbook/docs/frontend.md) | 33 | 0 |
| Added | [`safrs_playbook/docs/queries.md`](../safrs_playbook/docs/queries.md) | 28 | 0 |
| Added | [`safrs_playbook/docs/quickstart.md`](../safrs_playbook/docs/quickstart.md) | 55 | 0 |
| Added | [`safrs_playbook/docs/relationships.md`](../safrs_playbook/docs/relationships.md) | 44 | 0 |
| Added | [`safrs_playbook/docs/troubleshooting.md`](../safrs_playbook/docs/troubleshooting.md) | 17 | 0 |
| Added | [`safrs_playbook/starter/.gitignore`](../safrs_playbook/starter/.gitignore) | 8 | 0 |
| Added | [`safrs_playbook/starter/backend/app.py`](../safrs_playbook/starter/backend/app.py) | 41 | 0 |
| Added | [`safrs_playbook/starter/backend/db.py`](../safrs_playbook/starter/backend/db.py) | 24 | 0 |
| Added | [`safrs_playbook/starter/backend/metadata.py`](../safrs_playbook/starter/backend/metadata.py) | 33 | 0 |
| Added | [`safrs_playbook/starter/backend/models.py`](../safrs_playbook/starter/backend/models.py) | 61 | 0 |
| Added | [`safrs_playbook/starter/backend/requirements.txt`](../safrs_playbook/starter/backend/requirements.txt) | 72 | 0 |
| Added | [`safrs_playbook/starter/backend/seed.py`](../safrs_playbook/starter/backend/seed.py) | 20 | 0 |
| Added | [`safrs_playbook/starter/frontend/index.html`](../safrs_playbook/starter/frontend/index.html) | 9 | 0 |
| Added | [`safrs_playbook/starter/frontend/package-lock.json`](../safrs_playbook/starter/frontend/package-lock.json) | 3389 | 0 |
| Added | [`safrs_playbook/starter/frontend/package.json`](../safrs_playbook/starter/frontend/package.json) | 28 | 0 |
| Added | [`safrs_playbook/starter/frontend/playwright.config.ts`](../safrs_playbook/starter/frontend/playwright.config.ts) | 15 | 0 |
| Added | [`safrs_playbook/starter/frontend/safrs-jsonapi-client.patch`](../safrs_playbook/starter/frontend/safrs-jsonapi-client.patch) | 136 | 0 |
| Added | [`safrs_playbook/starter/frontend/src/dataProvider.ts`](../safrs_playbook/starter/frontend/src/dataProvider.ts) | 12 | 0 |
| Added | [`safrs_playbook/starter/frontend/src/errors.ts`](../safrs_playbook/starter/frontend/src/errors.ts) | 55 | 0 |
| Added | [`safrs_playbook/starter/frontend/src/main.tsx`](../safrs_playbook/starter/frontend/src/main.tsx) | 9 | 0 |
| Added | [`safrs_playbook/starter/frontend/src/no-files.ts`](../safrs_playbook/starter/frontend/src/no-files.ts) | 4 | 0 |
| Added | [`safrs_playbook/starter/frontend/src/resources.tsx`](../safrs_playbook/starter/frontend/src/resources.tsx) | 85 | 0 |
| Added | [`safrs_playbook/starter/frontend/tests/errors.spec.ts`](../safrs_playbook/starter/frontend/tests/errors.spec.ts) | 100 | 0 |
| Added | [`safrs_playbook/starter/frontend/tests/smoke.spec.ts`](../safrs_playbook/starter/frontend/tests/smoke.spec.ts) | 60 | 0 |
| Added | [`safrs_playbook/starter/frontend/tsconfig.json`](../safrs_playbook/starter/frontend/tsconfig.json) | 7 | 0 |
| Added | [`safrs_playbook/starter/frontend/vite.config.ts`](../safrs_playbook/starter/frontend/vite.config.ts) | 12 | 0 |
| Added | [`safrs_playbook/starter/reference/admin.yaml`](../safrs_playbook/starter/reference/admin.yaml) | 95 | 0 |
| Added | [`safrs_playbook/starter/run.sh`](../safrs_playbook/starter/run.sh) | 34 | 0 |
| Added | [`safrs_playbook/starter/setup.sh`](../safrs_playbook/starter/setup.sh) | 32 | 0 |
| Added | [`safrs_playbook/starter/tests/test_api.py`](../safrs_playbook/starter/tests/test_api.py) | 89 | 0 |
| Added | [`safrs_playbook/starter/verify.sh`](../safrs_playbook/starter/verify.sh) | 10 | 0 |
| Removed | [`setup.cfg`](https://github.com/thomaxxl/safrs/blob/0c2af4af9d29af9b59e8f1739c529e95a27fb766/setup.cfg) | 0 | 16 |
| Modified (100755 → 100644) | [`setup.py`](../setup.py) | 3 | 67 |
| Added | [`skills/safrs-api-design/SKILL.md`](../skills/safrs-api-design/SKILL.md) | 51 | 0 |
| Added | [`skills/safrs-api-design/agents/openai.yaml`](../skills/safrs-api-design/agents/openai.yaml) | 4 | 0 |
| Added | [`skills/safrs-api-design/references/access-and-writes.md`](../skills/safrs-api-design/references/access-and-writes.md) | 68 | 0 |
| Added | [`skills/safrs-api-design/references/requests.md`](../skills/safrs-api-design/references/requests.md) | 66 | 0 |
| Added | [`skills/safrs-api-design/references/review.md`](../skills/safrs-api-design/references/review.md) | 21 | 0 |
| Modified | [`tests/Readme.md`](../tests/Readme.md) | 56 | 1 |
| Added | [`tests/check_fastapi_logicbank.py`](../tests/check_fastapi_logicbank.py) | 55 | 0 |
| Added | [`tests/check_install.py`](../tests/check_install.py) | 79 | 0 |
| Added | [`tests/jsonapi/README.md`](../tests/jsonapi/README.md) | 99 | 0 |
| Added | [`tests/jsonapi/app.py`](../tests/jsonapi/app.py) | 97 | 0 |
| Added | [`tests/jsonapi/audit.py`](../tests/jsonapi/audit.py) | 226 | 0 |
| Added | [`tests/jsonapi/test_baseline.py`](../tests/jsonapi/test_baseline.py) | 105 | 0 |
| Added | [`tests/performance/conftest.py`](../tests/performance/conftest.py) | 123 | 0 |
| Added | [`tests/performance/perf_telemetry.py`](../tests/performance/perf_telemetry.py) | 105 | 0 |
| Added | [`tests/performance/test_requests.py`](../tests/performance/test_requests.py) | 250 | 0 |
| Added | [`tests/performance/test_telemetry.py`](../tests/performance/test_telemetry.py) | 130 | 0 |
| Added | [`tests/test_adapter_edge_contracts.py`](../tests/test_adapter_edge_contracts.py) | 168 | 0 |
| Added | [`tests/test_api_doc_jabase.py`](../tests/test_api_doc_jabase.py) | 140 | 0 |
| Added | [`tests/test_attr_parse.py`](../tests/test_attr_parse.py) | 193 | 0 |
| Added | [`tests/test_attribute_parsing_parity.py`](../tests/test_attribute_parsing_parity.py) | 126 | 0 |
| Added | [`tests/test_authorization_registry.py`](../tests/test_authorization_registry.py) | 1332 | 0 |
| Added | [`tests/test_demo_dependency_hygiene.py`](../tests/test_demo_dependency_hygiene.py) | 112 | 0 |
| Added | [`tests/test_docs_security.py`](../tests/test_docs_security.py) | 237 | 0 |
| Added | [`tests/test_fastapi_authorization_contract.py`](../tests/test_fastapi_authorization_contract.py) | 638 | 0 |
| Added | [`tests/test_fastapi_dependencies.py`](../tests/test_fastapi_dependencies.py) | 497 | 0 |
| Modified | [`tests/test_fastapi_error_handling.py`](../tests/test_fastapi_error_handling.py) | 102 | 25 |
| Modified | [`tests/test_fastapi_jsonapi_shape.py`](../tests/test_fastapi_jsonapi_shape.py) | 46 | 2 |
| Modified | [`tests/test_fastapi_parity_semantics.py`](../tests/test_fastapi_parity_semantics.py) | 192 | 3 |
| Added | [`tests/test_fastapi_request_attr_docs.py`](../tests/test_fastapi_request_attr_docs.py) | 279 | 0 |
| Added | [`tests/test_fastapi_session_factory.py`](../tests/test_fastapi_session_factory.py) | 249 | 0 |
| Added | [`tests/test_fastapi_tag_descriptions.py`](../tests/test_fastapi_tag_descriptions.py) | 56 | 0 |
| Added | [`tests/test_fastapi_transactions.py`](../tests/test_fastapi_transactions.py) | 89 | 0 |
| Added | [`tests/test_filtering_edge_coverage.py`](../tests/test_filtering_edge_coverage.py) | 289 | 0 |
| Modified | [`tests/test_flask_jsonapi_contract_docs.py`](../tests/test_flask_jsonapi_contract_docs.py) | 96 | 0 |
| Added | [`tests/test_json_type_upgrade.py`](../tests/test_json_type_upgrade.py) | 113 | 0 |
| Added | [`tests/test_jsonapi_attr_runtime.py`](../tests/test_jsonapi_attr_runtime.py) | 173 | 0 |
| Added | [`tests/test_jsonapi_filters_context.py`](../tests/test_jsonapi_filters_context.py) | 254 | 0 |
| Added | [`tests/test_northwind_demo.py`](../tests/test_northwind_demo.py) | 62 | 0 |
| Added | [`tests/test_openapi_helper_coverage.py`](../tests/test_openapi_helper_coverage.py) | 246 | 0 |
| Modified | [`tests/test_packaging_extras.py`](../tests/test_packaging_extras.py) | 32 | 17 |
| Added | [`tests/test_policy_boundaries.py`](../tests/test_policy_boundaries.py) | 355 | 0 |
| Added | [`tests/test_policy_filter_contracts.py`](../tests/test_policy_filter_contracts.py) | 265 | 0 |
| Added | [`tests/test_relationship_include_count.py`](../tests/test_relationship_include_count.py) | 251 | 0 |
| Added | [`tests/test_relationship_read_optimization.py`](../tests/test_relationship_read_optimization.py) | 941 | 0 |
| Added | [`tests/test_request_edge_contracts.py`](../tests/test_request_edge_contracts.py) | 331 | 0 |
| Added | [`tests/test_rpc_runtime.py`](../tests/test_rpc_runtime.py) | 276 | 0 |
| Added | [`tests/test_runtime_helper_coverage.py`](../tests/test_runtime_helper_coverage.py) | 231 | 0 |
| Added | [`tests/test_schema_edge_contracts.py`](../tests/test_schema_edge_contracts.py) | 173 | 0 |
| Added | [`tests/test_scoped_count_plans.py`](../tests/test_scoped_count_plans.py) | 373 | 0 |
| Added | [`tests/test_security_reassessment.py`](../tests/test_security_reassessment.py) | 476 | 0 |
| Added | [`tests/test_security_regressions.py`](../tests/test_security_regressions.py) | 1419 | 0 |
| Added | [`tests/test_serialization_metadata.py`](../tests/test_serialization_metadata.py) | 296 | 0 |
| Added | [`tests/test_target_authorization.py`](../tests/test_target_authorization.py) | 499 | 0 |

## Packaged runtime source comparison

These SHA-256 digests cover the contents of each Python module in the published wheels.

| Module | PyPI 3.2.0 SHA-256 | PyPI 3.3.0 SHA-256 |
| --- | --- | --- |
| `safrs/__about__.py` | `9827afc0625020533694dcb060fdfcf5d08e3e6113ccba5790277d6b0e96bbff` | `44319ceb01b342ca7b0a51c7bc0275d005e0252ab0842ecff53b5cf294106c35` |
| `safrs/__init__.py` | `df5a8df5e853fee496c699c12d043745428a6701a0b716826aa591c33d26f10a` | `98e099dd9fa871f7af3f750e0a93ae4bc523368862351d2d919c03a5dec291bd` |
| `safrs/_legacy_json.py` | New | `698938adc37ce76ba3d37798a8e8e039817c504b1a68b0473be3421bce3ad5ee` |
| `safrs/_safrs_relationship.py` | `1321cf2bba24a031d33f0f6bb2a63aecc40a1b09a012ef571336c9e0676664d3` | `1321cf2bba24a031d33f0f6bb2a63aecc40a1b09a012ef571336c9e0676664d3` |
| `safrs/api_doc.py` | `53d8db67d2479b46cd7b660ae43022518d3659e0f851640a8d4ccfabdccaa94e` | `341b8679ee356b050377a41ea791cc1aa89dbc5715bdb09e063deeeb2d6b2674` |
| `safrs/api_methods.py` | `ee8d14e945ca8e809e2ca6e285b4cf5fdbc607be061ada7f7f6879e0c7f1da79` | `dfcb4f9070f50b660abcd2227e307012342769c0363db2da9cc3b4a4a37580ed` |
| `safrs/attr_parse.py` | `62d1f29a795cbcea07b35aeb075880c64a96683567b2a03abc55b66d29f854f3` | `e4bf50b33bbd9913b724bf339f010bc1aa4d959d5c19eb6bb0b1b6b5d682978f` |
| `safrs/authorization.py` | New | `a575bc315bc827d5280d5f31736f35315ee043fdb704c85f76270bef91d79c81` |
| `safrs/base.py` | `b48e2f557907425ff3cbd34565bfe9194027ec80915f6c1120a6acd28edbd5ab` | `1957c664fe1be9dd1927acf5722a1bb80a40359c915a5fcf8950be561fd05869` |
| `safrs/config.py` | `7babc1eea24d7144c88f489d3f41a9be64857559381ddf9fee37c770b8ad426a` | `62ddb6daca886d843841a3130edf551010dd91e6d7c2d021546b6fd082d9c003` |
| `safrs/errors.py` | `bfe7f850d77f8f9504815bb67cab926d4923ce28008d3de60992c64f89d892d6` | `d809bbb20e8304cf116aa32bc9589e40a54b9ff200fd63bd1a4108431376542f` |
| `safrs/fastapi/__init__.py` | `0d61bd3aff6a687af9390c291558c21d059f69fe47267b1fb38fd225eaf0bba8` | `2024591544bfc674007d813b1625509533c8f6741ca10cca8a5329d1d0500c5c` |
| `safrs/fastapi/api.py` | `08a42d8b08f9eb4ff47e532b86c6a73039246ae2b9df0f73ce5d5e090a0dd33e` | `656812c46d64a6b070aceba8fb0ce33cea4c79c3b8f8af38e831797c74820438` |
| `safrs/fastapi/authorization.py` | New | `44826ceeef45b864f915c79abc4b6eddaf783214f9991f264a00ed893aae5714` |
| `safrs/fastapi/openapi/__init__.py` | `06f81f9a7a6c77166d706c3db7cdb6ed357f37cb7b2e0bdd3da83f99178fb14b` | `06f81f9a7a6c77166d706c3db7cdb6ed357f37cb7b2e0bdd3da83f99178fb14b` |
| `safrs/fastapi/openapi/diff.py` | `43fab1e216a9ea286aa1e30fdc3cf301d7a1704b64c94705da24cc2972d3a618` | `43fab1e216a9ea286aa1e30fdc3cf301d7a1704b64c94705da24cc2972d3a618` |
| `safrs/fastapi/openapi/normalize.py` | `08a75a60ccefc751d4fb1a97c802363c5beb84a9886d151c0a7e25d684570661` | `08a75a60ccefc751d4fb1a97c802363c5beb84a9886d151c0a7e25d684570661` |
| `safrs/fastapi/relationships.py` | `a3f32e5fae63c46558d4592f0f1e87716ddea729c8cfa5c1c26bcda2f9c70d57` | `05232b39fd5499a0a2a6d0e3778978f2c4350b9987c13697355df74ee72e56f7` |
| `safrs/fastapi/responses.py` | `f1e0d6d04328276b754b3c829c6f9f1b3a64eccf34e32c46c40f917cf243bbdf` | `f1e0d6d04328276b754b3c829c6f9f1b3a64eccf34e32c46c40f917cf243bbdf` |
| `safrs/fastapi/schemas/__init__.py` | `9daf35d165d0c891d8487ffc9dede91911ab242164124b7d5b6d21e6476a4f8d` | `9daf35d165d0c891d8487ffc9dede91911ab242164124b7d5b6d21e6476a4f8d` |
| `safrs/fastapi/schemas/examples.py` | `88c6d70e4541ccabdfcbab71eba1f55b03af838cffed0dd28fc774d8bdc5fa2b` | `9f205405882f8544fd34c1b408498f24ad39389c8a3697e135df8926da77966d` |
| `safrs/fastapi/schemas/from_sqlalchemy.py` | `cd3bb5dd99b8dcdaa778e4b7ef1aeed0a9868623e4d6b9da1f2780a1fbfd4ef2` | `2f1790d81c25cd6b4542775ce646a758bae7a96a34247cee4caf7f729ca62188` |
| `safrs/fastapi/schemas/jsonapi_primitives.py` | `3f65b1884da491ff59a2bf144f19440e685fb37d8f52e63c02efa7a4ff79fa76` | `91cea315cf3e531c3ec22df681c4f80f72f848a00f3695e677d70153fe2ffeec` |
| `safrs/fastapi/schemas/registry.py` | `58fe3f4a0b2766047e9ab184fa82dcb6791e26a72884efe15484a95ab626a8ee` | `84809dcfceb0c21f8eb9b4f8d7f7361f5eeac8344a75d853357e6fda3c69f4f0` |
| `safrs/filtering.py` | `206f1c3eceb1f74f17b19a589aac1e83db2b1a301fa71ba9116e3767de0c5c88` | `3915a4901e5e37ee716332d77fe18e53d0d1adc8623887df394b59652101870f` |
| `safrs/jabase.py` | `d4c897ff1abe2d603d6f71560ba36c3b0037099a42bed83b931d6b37e39666b8` | `d4c897ff1abe2d603d6f71560ba36c3b0037099a42bed83b931d6b37e39666b8` |
| `safrs/json_encoder.py` | `f780231e5666c6dc37db69af3ad1348b63f36f25f67a50b9d0c3444225d6eb27` | `357895ee9249d98b0781eec5af25ecc51d0ba4f735910c7db66563f5f7bf9845` |
| `safrs/jsonapi.py` | `6202ce35d9a83e04e13a3f2001036d1a44f88d4385b1fb41a03e93da8762267c` | `b667c6ce14e11398ac3d1bb1666e0a9ebf9c44e9d8dece14ed1055aa7c95bd58` |
| `safrs/jsonapi_attr.py` | `89bc68fe016f2b259fa6c6cdf6901d06b43f20c0fa8488d91e32a159f9a0b428` | `5be5a5fad478dfc125c1d1a698ea2863b3b53fe6cbbec80a170cbf8d827cd7eb` |
| `safrs/jsonapi_context.py` | `07a562e6cc1b6cfb685889a288018dba62cfb2e29744f955d86538806bb1e445` | `022fd3bfa8ad265991980c0283cd03766181d6067a32e7798e1d7209e49242e5` |
| `safrs/jsonapi_filters.py` | `7f849c5ba51d18f095f04904109574979b382fda9447873e1b5228bf7b38feca` | `47f8845334ea5786559bedbc1df75d09814ef7d04fc529c2cfaed57e8b1c0d9c` |
| `safrs/jsonapi_formatting.py` | `148a2c9588f9fb199dbdbe9c9b92ea7f02d3790996656c0ee1e45509198ba6f5` | `17af4521a03571ddd93c6c2f5e650c0889521fb39ce7a6b745d0f5a3cbd86ce2` |
| `safrs/jsonapi_protocol.py` | New | `cedbf80a2567108b0824767e11d8f77343c9a8ee4be7a8139eb5ea9e669a0ce1` |
| `safrs/model_config.py` | `67e0221953ba40def54a5a0b5f1a9403547ee627abb176acaa76a9afc3ff004c` | `876470a894cb3cdaf7ffe2c2917894033d62c929e186662942c40123a60ed313` |
| `safrs/query_count.py` | New | `1b00120462262b0190010d222a3318d4ae351f521aba32d025d8cf4913eba68a` |
| `safrs/relationship_read.py` | New | `2808d7bbe1e1315d805ef7e3732580adbacdf572436a31265f77d2e6dcfe14b5` |
| `safrs/request.py` | `8e4f332b408d6929816f0b17b842053bd4076c02f446195e294f2d917a46356c` | `d3424775fd07f2176613e22f738222afd7fe80dd2d1e661f0e90efce302d7ce9` |
| `safrs/response.py` | `9eb6bea0a4d318982c80204baaa2728a2f7b598aa801f7aaf16b2435550ca6eb` | `9eb6bea0a4d318982c80204baaa2728a2f7b598aa801f7aaf16b2435550ca6eb` |
| `safrs/rpc.py` | New | `4d71cba47c1b7bf284dc01b1f98453bd74b5076c8492eb677163515e4bb8b0ac` |
| `safrs/runtime.py` | New | `9b269086a23d1dbb52bd3d173d669bcf57fe69a90d202317a093686bc7cb5f38` |
| `safrs/safrs_api.py` | `a7a9a7aa8db161af667c4a2526b80e5601be02a472fdd51665ac788ebf236f80` | `02d14bed1e726583cea91bdc2d0530e66764af1726d82a2b8244d516e6604df3` |
| `safrs/safrs_init.py` | `5c807a1d529d31cfc3d3938b1496d0dfd6f96e49ac6efdd1ceed23d384b2193e` | `ac29464778107ecac7242b0eb1844729d4eb65194bc273761b1fc0a8824d4e1d` |
| `safrs/safrs_types.py` | `7075f63a590119eb988072bd8bd82b7e97e186ec9e3cb675362843f608f15e5f` | `5a9e98726bdd71c92bf3bb4de4ed9e7c7174b4ae13a8f90d472971fdc97c0d25` |
| `safrs/swagger_doc.py` | `df4e712acb11eba1badbc5401bfb0ad8d236a2df6d224b4e60b04798e9fb5280` | `f894fb993b89db753ea90221f0c3ba39975a834197329f943443f911cfd0636e` |
| `safrs/tx.py` | `83e8901c91dba93b50d2058e9b10adb3f9ab3bc156199741860f9d98756cc02a` | `e4a6a1d3784c630192def2448f2ed11c632ab9dce5018c05e4f91cfd2906d474` |
| `safrs/util.py` | `120036ccbd1a3a9214cf7249e770a305009439ae36dcefa702f477218fbfa9af` | `8c770305e61d84c022358a29c3a106a9a618cf1a7b98f5e83b4f72411ae0f163` |

## All commits after 3.2.0

The list includes merge commits, newest first. The summaries describe intermediate changes. See the [release notes](../RELEASE_NOTES.md) for the resulting behavior.

- [`15beff8`](https://github.com/thomaxxl/safrs/commit/15beff88b534e4c40442eb95a1ce5d691dbf259e) Link the safrs-example Docker integration suite from the test guide
- [`41010a8`](https://github.com/thomaxxl/safrs/commit/41010a8d30818ced1367b9f52c3a774c9aea7c67) Merge pull request #209 from thomaxxl/test/fuzz-rollback-lifecycle
- [`ed48da6`](https://github.com/thomaxxl/safrs/commit/ed48da66318d3cdcd658e0d61d064719fd6ea3da) Keep rollback checks active under optimized Python
- [`2872b06`](https://github.com/thomaxxl/safrs/commit/2872b066ce8d71e3a5f84eefaeb102a3293f53a8) Isolate rejected PATCH fuzz examples and verify persisted state
- [`eb2fee3`](https://github.com/thomaxxl/safrs/commit/eb2fee3762a76f8daaa3fc73b51489871fb83909) Merge pull request #208 from thomaxxl/fix/relationship-pagination-counts
- [`9b17355`](https://github.com/thomaxxl/safrs/commit/9b17355e573fe267e40d004bedf76f970852e0e5) Keep scoped relationship totals in strict mode on both adapters
- [`b58b15c`](https://github.com/thomaxxl/safrs/commit/b58b15c918a3e25b1ffe3ba1ed69fba3bba960ad) Credit SAFRS 3.3.0 contributors and reporters in the release notes
- [`a72acd6`](https://github.com/thomaxxl/safrs/commit/a72acd657255721d37251c47f8da990c1c2c2068) Update 3.3.0 release notes and source inventory for PRs #205 through #207
- [`7935b19`](https://github.com/thomaxxl/safrs/commit/7935b196def5dde209bfa725b142cf3e7f23ed23) Merge PR #207: sort custom primary keys descending and preserve in-memory sorting
- [`f7c05c2`](https://github.com/thomaxxl/safrs/commit/f7c05c2f72fb8f9a3444f449b4a681191b7d080c) Merge PR #206: serialize Python enum values
- [`1a5f201`](https://github.com/thomaxxl/safrs/commit/1a5f201af07c03c52b95693fa041e7e684cfe5e0) Merge PR #205: parse boolean strings on resource writes
- [`731e310`](https://github.com/thomaxxl/safrs/commit/731e3102f31002be2296f1d158e47eb8628aed8f) Update 3.3.0 migration notes and regenerate the 3.2.0 source inventory
- [`f98b295`](https://github.com/thomaxxl/safrs/commit/f98b29520d4168e57740d25e30605a093a410c2f) Guide Flask and FastAPI users through 3.3 installation and relationship updates
- [`22481ed`](https://github.com/thomaxxl/safrs/commit/22481edd989b4e57995f6f45735fa31a4c535d52) Verify both JSON:API modes and distribution installs in CI and refresh CodeQL and npm checks
- [`2650895`](https://github.com/thomaxxl/safrs/commit/26508952865f2c4a52bc3f0830b397a77395e0ae) Remove generated docs and external verifier shims from source control and refresh the API reference
- [`66ddc3c`](https://github.com/thomaxxl/safrs/commit/66ddc3cff7d2df23c67f11d106264d99a9777b4d) Consolidate 3.3.0 package metadata and define working test and development extras
- [`369c37a`](https://github.com/thomaxxl/safrs/commit/369c37a663ed50359e8e1fab1c5ef15d8056e0d4) Install SAFRS 3.3.0 in the playbook and explain mode-specific relationship updates
- [`72ca968`](https://github.com/thomaxxl/safrs/commit/72ca9686df7a4005f164953f4a5775f5c1dde852) Build Northwind from the local FastAPI package and exercise the bundled demos
- [`20c05df`](https://github.com/thomaxxl/safrs/commit/20c05df1caf8959bf83374f19aca0da8b5265aa2) Apply descending order for sort on a non id primary key
- [`658f80e`](https://github.com/thomaxxl/safrs/commit/658f80ed4104d2e4d5cbf74face5f100a3ca646c) Encode Enum column values as their value
- [`39e3d49`](https://github.com/thomaxxl/safrs/commit/39e3d49ee2499ae1cbbcf1d369b3233d0b39036f) Parse boolean attribute strings instead of using bool()
- [`d90f15e`](https://github.com/thomaxxl/safrs/commit/d90f15e8e580c835dbaed791bf2809aa64a66f8f) Merge optional FastAPI installation and playbook error handling for 3.3.0
- [`b58f922`](https://github.com/thomaxxl/safrs/commit/b58f92202c4c8ee357d57994f163d226ca0beef5) Merge PR #202 to update the FastAPI demo frontend dependencies
- [`32f9931`](https://github.com/thomaxxl/safrs/commit/32f993189f395a09587410df7d74c72eadf37dcb) Merge opt-in JSON:API 1.2 compliance while preserving atomic PATCH checks
- [`5735e8f`](https://github.com/thomaxxl/safrs/commit/5735e8ff143edb7b92bd73e44df9def9533d01e2) Make FastAPI an opt-in SAFRS extra and verify both wheel installs in CI
- [`8857da7`](https://github.com/thomaxxl/safrs/commit/8857da7162efcbecd79377fde286d63b3c431c19) Show SAFRS validation errors on React-admin inputs and preserve failed edits
- [`a953ea6`](https://github.com/thomaxxl/safrs/commit/a953ea628d7f8d67bc1e4df55671ed5fa824bd42) Merge pull request #204 from thomaxxl/fix/atomic-relationship-targets
- [`ec99529`](https://github.com/thomaxxl/safrs/commit/ec9952991562dc14190a9c2f85a1fd7a4f2391e7) Add the SAFRS API design skill and connect it to the playbook
- [`38685fd`](https://github.com/thomaxxl/safrs/commit/38685fd1a90f127510b239bd1e7544e36588ab88) Add the SAFRS FastAPI and React-admin playbook with a runnable order app
- [`00d213a`](https://github.com/thomaxxl/safrs/commit/00d213ac9a3570d47c158da06aeca2639411cb45) Merge pull request #203 from thomaxxl/fix/atomic-relationship-targets
- [`d7c049f`](https://github.com/thomaxxl/safrs/commit/d7c049f33448af57d8e50f07fd8872344ac868e7) Document JSONType upgrade compatibility, limits and 3.3.0 verification
- [`fee1cdb`](https://github.com/thomaxxl/safrs/commit/fee1cdb61e1aa5bb21a6dd1148b30e2b7501b461) Read SAFRS 3.2 JSONType data with a bounded data-only decoder and keep UTF-8 writes
- [`454a114`](https://github.com/thomaxxl/safrs/commit/454a114c48749d6e36a8c80b480e8de96abbe80a) Update FastAPI demo frontend dependencies to address Dependabot alerts
- [`0496dd8`](https://github.com/thomaxxl/safrs/commit/0496dd86fe550954850c6a3600e648a77dbd45de) Document 3.3.0 compatibility matrix and verified JSONType upgrade risk
- [`cc3324e`](https://github.com/thomaxxl/safrs/commit/cc3324e771d80f68ebe8d92a036578828b6fd816) Document SAFRS 3.3.0 changes since 3.2.0
- [`1c73bff`](https://github.com/thomaxxl/safrs/commit/1c73bff3c3ed2bb39c8c4da358b9c97cd967f5c9) Lift FastAPI cap and test both FastAPI versions against both SQLAlchemy versions
- [`70c53b4`](https://github.com/thomaxxl/safrs/commit/70c53b49bc0ed0201beba93a174778eb2e2e0299) Preserve FastAPI policy resolution and generator cleanup across router and dependency changes
- [`009ce6e`](https://github.com/thomaxxl/safrs/commit/009ce6e67728b6eac70fefea7f22868073bd320e) Bound FastAPI to supported routing API and update Flask-Cors
- [`c28518d`](https://github.com/thomaxxl/safrs/commit/c28518dd6071ddd8fa52c1681ef31519e51082af) Exercise SAFRS with SQLAlchemy 2.0.48 and 2.1.10 in CI
- [`7fcfae8`](https://github.com/thomaxxl/safrs/commit/7fcfae81fbe00cfb0273892f3c639934104ca475) Support SQLAlchemy 2.1 dynamic relationships and unknown column types
- [`85d4120`](https://github.com/thomaxxl/safrs/commit/85d4120c6bd4947050a10a94f30fa68a05a72009) Bump SAFRS version to 3.3.0
- [`4d9a00c`](https://github.com/thomaxxl/safrs/commit/4d9a00c6eca782f8f81717bfc884823efc8f31ba) Reject missing or changed resource PATCH linkage before writing attributes on both adapters
- [`aedcc9b`](https://github.com/thomaxxl/safrs/commit/aedcc9b31c67fc0b426e41641f37258a00e0fbf6) Keep numbered pagination on the first page and preserve valid limits for nonpositive inputs
- [`25763b7`](https://github.com/thomaxxl/safrs/commit/25763b75ca524fbff049dcbe22fd3ece73a40b7c) Add fuzz profiles, stateful HTTP campaigns and backend parity checks
- [`02260eb`](https://github.com/thomaxxl/safrs/commit/02260ebe2fe3a17d3d02dced6e472daef5e66ff7) Default to legacy JSON:API behavior and make strict compliance opt-in per app
- [`b4ecf4b`](https://github.com/thomaxxl/safrs/commit/b4ecf4bb7b7431e1a47b6584bf0de8659a76a9d4) Resolve audited JSON:API gaps across Flask and FastAPI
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
base=0c2af4af9d29af9b59e8f1739c529e95a27fb766
release=15beff88b534e4c40442eb95a1ce5d691dbf259e
git diff --no-renames --shortstat "$base" "$release" -- . ':(exclude)RELEASE_NOTES.md' ':(exclude)docs/changes-3.2.0-to-3.3.0.md'
git diff --no-renames --name-status "$base" "$release" -- . ':(exclude)RELEASE_NOTES.md' ':(exclude)docs/changes-3.2.0-to-3.3.0.md'
git diff --no-renames --numstat "$base" "$release" -- . ':(exclude)RELEASE_NOTES.md' ':(exclude)docs/changes-3.2.0-to-3.3.0.md'
git log --oneline "$base..$release"
```
