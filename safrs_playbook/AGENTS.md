# SAFRS starter technical map

- [Quickstart](docs/quickstart.md) covers setup, ports, dependency revisions and isolated tests.
- [Models](starter/backend/models.py) and `EXPOSED` define the public resources. Standard CRUD and relationship routes come from `SafrsFastAPI`.
- The [SAFRS API design skill](../skills/safrs-api-design/SKILL.md) covers resource design, relationship writes and access checks when extending the starter.
- [Metadata](starter/backend/metadata.py) produces the live client schema. [admin.yaml](starter/reference/admin.yaml) is a snapshot for tests.
- [Provider](starter/frontend/src/dataProvider.ts) loads the schema and creates the React-admin adapter. [Resource components](starter/frontend/src/resources.tsx) consume normalized records and invoke RPCs through the provider.
- [Verification](starter/verify.sh) runs API tests, TypeScript, Vite and Chromium on disposable data.
