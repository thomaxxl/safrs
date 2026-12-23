import { withErrors } from './errors'
import type { DataProvider } from 'react-admin'
import { createDataProviderSync, loadAdminYamlFromUrl, normalizeAdminYaml } from 'safrs-jsonapi-client'

export async function bootstrap() {
  const raw = await loadAdminYamlFromUrl('/ui/admin/admin.yaml', window.fetch.bind(window))
  const schema = normalizeAdminYaml(raw)
  if (!Object.keys(schema.resources).length) throw new Error('Empty resource schema')
  const provider = createDataProviderSync({ schema, autoIncludeToOne: false, apiRoot: new URL('/api/', location.origin).href })
  // The client has a non-generic record signature. React-admin uses generic records.
  return { schema, dataProvider: withErrors(provider as unknown as DataProvider, schema.resources) }
}
