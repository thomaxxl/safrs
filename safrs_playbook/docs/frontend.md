# React-admin bootstrap

[main.tsx](../starter/frontend/src/main.tsx) renders one `Admin` with resources returned by [resources.tsx](../starter/frontend/src/resources.tsx). [dataProvider.ts](../starter/frontend/src/dataProvider.ts) uses the package directly.

```ts
const raw = await loadAdminYamlFromUrl('/ui/admin/admin.yaml', window.fetch.bind(window))
const schema = normalizeAdminYaml(raw)
const provider = createDataProviderSync({
  schema,
  autoIncludeToOne: false,
  apiRoot: new URL('/api/', location.origin).href,
})
```

The Vite proxy forwards `/api`, `/ui` and `/jsonapi.json` to FastAPI. The client also exports a Node file loader. [Vite](../starter/frontend/vite.config.ts) aliases its filesystem import to a browser stub. Use the URL loader in browser code.

The starter requests the parent labels rendered by each list through React-admin query metadata. See [relationship loading](relationships.md) for per-relationship overrides and performance checks.

Each normalized resource registers a list, show, create and edit page. The field loop selects `TextInput`, `NumberInput` or a relationship selector. Required fields get React-admin validation. The adapter handles JSON:API write envelopes and excludes unrecognized keys. Edits use pessimistic mutations so the redirect follows server success.

The [error adapter](errors.md) maps JSON:API pointers to editable inputs and general messages to notifications.

## Override one resource

Import your own React-admin page and replace the corresponding prop in the generated resource.

```tsx
list={name === 'Customer' ? CustomerList : ListPage}
```

Custom pages can use `useGetList`, `useGetOne` and `useDataProvider`. Preserve the provider record, including string `id`, `ja_type`, `attributes`, `relationships`, top-level attributes and hydrated objects. Returning only flattened attributes breaks relationship reads.

The production build emits static files to `frontend/dist`. A static server needs equivalent proxy routes. The starter runs Vite locally.
