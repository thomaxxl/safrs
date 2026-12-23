import { createRoot } from 'react-dom/client'
import { Admin } from 'react-admin'
import { bootstrap } from './dataProvider'
import { resources } from './resources'

const root = createRoot(document.getElementById('root')!)
bootstrap().then(({ schema, dataProvider }) => {
  root.render(<Admin dataProvider={dataProvider}>{resources(schema)}</Admin>)
}).catch(() => root.render(<p role="alert">Cannot load the admin schema. Check the server and reload.</p>))
