# Northwind frontend

This React-admin application loads [the admin schema](../reference/nw-admin.yaml)
and uses `safrs-jsonapi-client` to access the Northwind API.

For the complete application, [run the Docker demo](../README.md).
For standalone development, run the [backend](../backend/README.md) on port
5656 first. From this directory, use Node.js 24 and Git.

```bash
npm ci
VITE_API_ROOT=http://127.0.0.1:5656/api \
VITE_ADMIN_YAML_URL=http://127.0.0.1:5656/ui/admin/admin.yaml \
VITE_HMR_CLIENT_PORT=5173 npm run dev
```

Open <http://127.0.0.1:5173/admin-app/>. When served behind the Docker demo's
nginx proxy, the frontend uses the same-origin `/api` and
`/ui/admin/admin.yaml` paths.

The [shared runtime](src/shared-runtime/) builds resource views from the
schema. [Resource registration](src/resources.tsx) and [admin views](src/admin/)
are the main customization points. Run `npm run build` for the TypeScript
check and production build.
