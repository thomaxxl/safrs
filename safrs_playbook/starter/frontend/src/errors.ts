import { HttpError, type DataProvider } from 'react-admin'
import { JsonApiHttpError, jsonApiIssues, type SchemaResource } from 'safrs-jsonapi-client'

function inputName(pointer: string | undefined, resource: SchemaResource) {
  const match = pointer?.match(/^\/data\/(attributes|relationships)\/([^/]+)(?:\/data(?:\/id)?)?$/)
  if (!match) return
  const key = match[2].replace(/~1/g, '/').replace(/~0/g, '~')
  let name = key
  if (match[1] === 'relationships') {
    const rel = resource.relationships.find(r => r.name === key && r.direction === 'toone')
    if (!rel || rel.fks.length !== 1) return
    name = rel.fks[0]
  } else if (pointer !== '/data/attributes/' + match[2]) return
  // Only bind known, editable, flat inputs. Never pass an arbitrary path to the form.
  if (!/^[A-Za-z_]\w*$/.test(name) || name in Object.prototype || name === 'root') return
  return resource.attributeConfigs.find(a => a.name === name && !a.hideEdit)?.name
}

function adminError(error: unknown, form?: SchemaResource) {
  if (error instanceof Error && error.name === 'AbortError') return error
  if (!(error instanceof JsonApiHttpError)) {
    return new HttpError('The request could not be completed.', 0)
  }
  const { status, message } = error
  if (!form) return new HttpError(message, status)

  const fields: Record<string, string> = {}
  const general = new Set<string>()
  for (const issue of jsonApiIssues(status, error.errors)) {
    const name = inputName(issue.pointer, form)
    if (!name) general.add(issue.message)
    else fields[name] = [fields[name], issue.message].filter(Boolean).join(' ')
  }
  if (!Object.keys(fields).length) return new HttpError(message, status)
  // React-admin uses root.serverError for the notification on mixed errors.
  const root = general.size ? { root: { serverError: [...general].join(' ') } } : {}
  return new HttpError(message, status, { errors: { ...fields, ...root } })
}

export function withErrors(provider: DataProvider, resources: Record<string, SchemaResource>) {
  return new Proxy(provider, {
    get(target, key, receiver) {
      const method = Reflect.get(target, key, receiver)
      if (typeof method !== 'function') return method
      return async (resource: string, ...args: unknown[]) => {
        try {
          return await method.call(target, resource, ...args)
        } catch (error) {
          const form = key === 'create' || key === 'update' ? resources[resource] : undefined
          throw adminError(error, form)
        }
      }
    },
  })
}
