# SAFRS documentation

Start with the [developer wiki](https://github.com/thomaxxl/safrs/wiki),
the [release notes](../RELEASE_NOTES.md) or the [playbook](../safrs_playbook/README.md).

- [Authorization registry](authorization-registry.md)
- [FastAPI sessions and authorization](fastapi-security.md)
- [Adapter behavior](fastapi-parity.md)
- [Request limits and security](security-hardening.md)
- [Existing databases](ExposeDB.md)

To generate the API reference locally, run the following from the repository root.

```sh
python -m pip install -e ".[dev]"
python -m sphinx -b html docs docs/_build/html
```
