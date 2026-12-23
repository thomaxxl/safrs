import { createRoot } from 'react-dom/client'
import { Admin } from 'react-admin'
import { bootstrap } from './dataProvider'
import { resources } from './resources'

const root = createRoot(document.getElementById('root')!)
bootstrap().then(({ schema, dataProvider }) => {
  root.render(<Admin dataProvider={dataProvider}>{resources(schema)}</Admin>)
}).catch(error => root.render(<p role="alert">{String(error)}</p>))
