# Display SAFRS errors in React-admin

A failed write can return several JSON:API errors. Send a short, public explanation in each `detail`. Use a JSON Pointer into the submitted document for field validation.

```json
{
  "errors": [
    {
      "status": "422",
      "title": "Invalid email",
      "detail": "Enter a work email address.",
      "source": { "pointer": "/data/attributes/email" }
    },
    { "status": "422", "detail": "Review your registration." }
  ]
}
```

The email input shows “Enter a work email address.” React-admin displays “Review your registration.” in a notification. Both create and edit wait for success before navigating. The user can correct the current values and save again.

## Client and form mapping

The client exposes `JsonApiHttpError.status`, `.message`, `.errors` and `.body`. Its `jsonApiIssues(status, errors)` helper returns messages and optional pointers in response order. It prefers a usable detail, then the title, then an HTTP fallback.

[errors.ts](../starter/frontend/src/errors.ts) translates failures into React-admin `HttpError` instances at the provider boundary. The original response stays out of the form. For create and update, the example above produces this React-admin error body.

```json
{
  "errors": {
    "email": "Enter a work email address.",
    "root": { "serverError": "Review your registration." }
  }
}
```

- Attribute pointers map to editable inputs in the resource schema. Messages for the same input are combined in order.
- A to-one relationship pointer such as `/data/relationships/customer/data/id` maps to the single foreign key declared in `tab_groups`, here `customer_id`.
- Unknown, hidden, composite and unsupported paths become general messages. Untrusted pointers never become arbitrary nested form paths.
- General errors use React-admin notifications. When a response contains only field errors, React-admin also displays its standard invalid-form reminder.

## Status handling

| Failure | Visible behavior |
| --- | --- |
| 401 | Prompt the user to sign in. The local demo has no login or automatic retry. |
| 403 | Report insufficient permission. |
| 409 | Show the conflict detail or a generic conflict message. Preserve the attempted edit. |
| 400 or 422 | Display field errors and general messages as available. |
| 5xx | Show a generic server failure. |
| Rejected fetch | Show a connection message. Cancellation stays separate. |

[Resource components](../starter/frontend/src/resources.tsx) use the provider message for failed reads and RPCs. Failed detail loads return to the list. Before React-admin mounts, schema load failures show a fixed alert.

Keep exceptions, stack traces and SQL out of API responses. The client suppresses raw response bodies, sensitive status details, multiline diagnostics and common exception patterns. A short 4xx message can still contain private information. Only send text intended for the user.

## Browser coverage

Run `./verify.sh` from the starter. [Chromium tests](../starter/frontend/tests/errors.spec.ts) intercept selected requests to simulate failures, check visible messages and retained input, and retry a corrected create against FastAPI. The [API suite](../starter/tests/test_api.py) separately verifies rollback on a rejected commit.
