# Troubleshooting

| Symptom | Check |
| --- | --- |
| No matching distribution for SAFRS 3.3.0 | In a standalone copy, run `SAFRS_SOURCE=/absolute/path/to/safrs ./setup.sh` with the source checkout or point it to your wheel. |
| Empty or missing resources | Read `/ui/admin/admin.yaml` through port 5173. Confirm the model is in `EXPOSED`, the backend restarted and its collection appears in `/jsonapi.json`. |
| Requests contain `/api/api/` | Use a bare collection key in YAML. The provider already supplies `/api/`. |
| Missing client module or filesystem import | Run `./setup.sh` from the copy. The client needs built `dist` files and the Vite alias for `fs/promises`. |
| POST succeeds but a new record disappears | Check the installed SAFRS revision, transaction scope and session cleanup order. Run the CRUD and failed-commit tests. |
| Last page is empty or loses its parent | Check `meta.count`, `links.next` and the installed SAFRS version. Run the relationship pagination test. |
| Blank related fields | Check the exact ORM relationship name, include query, `included` and target `user_key`. |
| List remains empty after a deletion | Clear the saved React-admin field filters. |
| Old SQLite columns | Use a new `STARTER_DB` path or migrate the existing schema. |
| Browser executable missing | Run `(cd frontend && npx playwright install chromium)`. |
| Port in use | Change `API_PORT` and `UI_PORT` for development. The browser suite reserves 15657 and 15174 and refuses to reuse an existing server. |

Vite may warn about the single JavaScript bundle exceeding 500 kB. The example uses eager loading. The warning does not prevent the build.
