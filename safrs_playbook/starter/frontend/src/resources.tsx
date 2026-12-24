import {
  ArrayField, Button, HttpError, Create, Datagrid, useDataProvider, useNotify, useRedirect, useRecordContext, useRefresh, Edit, List, NumberInput, ReferenceInput, Resource, SelectInput,
  Show, SimpleForm, SimpleShowLayout, TextField, TextInput, required,
} from 'react-admin'
import type { Schema } from 'safrs-jsonapi-client'

function useReadError(resource?: string) {
  const notify = useNotify()
  const redirect = useRedirect()
  return (error: unknown) => {
    notify(error instanceof HttpError ? error.message : 'Could not load data.', { type: 'error' })
    if (resource) redirect('list', resource)
  }
}

function SubmitOrder() {
  const order = useRecordContext()
  const provider = useDataProvider()
  const refresh = useRefresh()
  const notify = useNotify()
  if (!order || order.status !== 'draft') return null
  return <Button label="Submit order" onClick={async () => {
    try {
      await provider.execute('Order', { id: order.id, action: 'submit' })
      refresh()
    } catch (error) {
      notify(error instanceof HttpError ? error.message : 'Order submission failed.', { type: 'error' })
    }
  }} />
}

export function resources(schema: Schema) {
  return Object.entries(schema.resources).map(([name, resource]) => {
    const { attributeConfigs: attrs, relationships } = resource
    const parent = (key: string) => relationships.find(r => r.direction === 'toone' && r.fks.includes(key))
    const fields = attrs.map(({ name: key, hideEdit }) => {
      const rel = parent(key)
      const source = rel ? rel.name + '.' + schema.resources[rel.targetResource].userKey : key
      return <TextField key={key} source={source} label={rel?.name ?? key}
        sortBy={key} sortable={!hideEdit} />
    })
    const form = <SimpleForm>
      {attrs.filter(a => !a.hideEdit).map(a => {
        const rel = parent(a.name)
        const validate = a.required ? required() : undefined
        if (rel) return <ReferenceInput key={a.name} source={a.name} reference={rel.targetResource}>
          <SelectInput label={rel.name} validate={validate}
            format={v => v == null ? '' : String(v)} parse={v => v === '' ? null : Number(v)} />
        </ReferenceInput>
        const Input = a.type === 'int' ? NumberInput : TextInput
        return <Input key={a.name} source={a.name} validate={validate} />
      })}
    </SimpleForm>
    const filters = attrs.filter(a => a.type === 'str' && !a.hideEdit)
      .map(a => <TextInput key={a.name} source={a.name} alwaysOn />)
    const listIncludes = relationships.filter(r => r.direction === 'toone' &&
      attrs.some(a => parent(a.name) === r)).map(r => r.name)
    const ListPage = () => <List queryOptions={{ onError: useReadError(), retry: false, meta: { include: listIncludes } }} filters={filters} sort={{ field: 'id', order: 'ASC' }}>
      <Datagrid rowClick="show" bulkActionButtons={false}><TextField source="id" />{fields}</Datagrid>
    </List>
    const children = relationships.filter(r => r.direction === 'tomany')
    const include = relationships.map(r => r.name)
    if (name === 'Order') include.push('lines.product')
    const ShowPage = () => <Show queryOptions={{ onError: useReadError(name), meta: { include } }}>
      <SimpleShowLayout>
        <TextField source="id" />
        {fields}
        {children.map(rel => <ArrayField key={rel.name} source={rel.name}>
          <Datagrid bulkActionButtons={false} rowClick={false}>
            <TextField source="id" />
            {name === 'Order' && <TextField source="product.name" label="Product" />}
            {schema.resources[rel.targetResource].attributeConfigs
              .filter(a => !a.name.endsWith('_id'))
              .map(a => <TextField key={a.name} source={a.name} />)}
          </Datagrid>
        </ArrayField>)}
        {name === 'Order' && <SubmitOrder />}
      </SimpleShowLayout>
    </Show>
    const CreatePage = () => <Create mutationMode="pessimistic" redirect="show">{form}</Create>
    const EditPage = () => <Edit queryOptions={{ onError: useReadError(name) }} mutationMode="pessimistic" redirect="show">{form}</Edit>
    return <Resource key={name} name={name} recordRepresentation={resource.userKey}
      list={ListPage} show={ShowPage} create={CreatePage} edit={EditPage} />
  })
}
