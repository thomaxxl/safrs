// The shared client also exports a Node-only YAML loader.
export function readFile(): never {
  throw new Error('Use loadAdminYamlFromUrl in a browser')
}
