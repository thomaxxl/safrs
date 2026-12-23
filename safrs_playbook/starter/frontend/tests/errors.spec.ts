import { expect, test } from '@playwright/test'

test('mixed validation errors stay next to inputs and allow a corrected save', async ({ page }) => {
  await page.goto('/#/Customer/create')
  const name = page.getByRole('textbox', { name: 'Name' })
  const email = page.getByRole('textbox', { name: 'Email' })
  await name.fill('Sam')
  await email.fill('sam@example.org')
  await page.route('**/api/Customer', route => route.fulfill({
    status: 422, json: { errors: [
      { title: 'Invalid', detail: 'Enter a full name.', source: { pointer: '/data/attributes/name' } },
      { detail: 'Already registered.', source: { pointer: '/data/attributes/email' } },
      { title: 'Choose a work address.', source: { pointer: '/data/attributes/email' } },
      { detail: 'Review your registration.' },
      { detail: 'Unknown field.', source: { pointer: '/data/attributes/unknown' } },
    ] },
  }), { times: 1 })
  const save = page.getByRole('button', { name: 'Save' })
  await save.click()
  await expect(page.getByText('Enter a full name.')).toBeVisible()
  await expect(page.getByText('Already registered. Choose a work address.')).toBeVisible()
  await expect(page.getByText('Review your registration. Unknown field.')).toBeVisible()
  await expect(name).toHaveAttribute('aria-invalid', 'true')
  await expect(email).toHaveAttribute('aria-invalid', 'true')
  await expect(name).toHaveValue('Sam')
  await expect(email).toHaveValue('sam@example.org')
  await name.fill('Sam Green')
  await email.fill('sam.green@example.org')
  await save.click()
  await expect(page).toHaveURL(/#\/Customer\/\d+\/show/)
  await expect(page.getByText('sam.green@example.org')).toBeVisible()
})

for (const [status, message] of [
  [401, 'Sign in to continue.'],
  [403, 'You do not have permission to do that.'],
  [409, 'Customer changed. Reload before saving.'],
  [500, 'The server could not complete the request. Try again later.'],
  [0, 'Cannot reach the server. Check your connection and try again.'],
] as const) {
  test('edit preserves unsaved input on failure ' + status, async ({ page }) => {
    await page.goto('/#/Customer/1')
    const name = page.getByRole('textbox', { name: 'Name' })
    await expect(name).toHaveValue('Ada Reed')
    await name.fill('Changed name')
    await page.route('**/api/Customer/1', route => {
      if (route.request().method() !== 'PATCH') return route.continue()
      if (!status) return route.abort()
      const errors = status === 409
        ? [{ title: 'Conflict', detail: 'Customer changed.' }, { title: 'Reload before saving.' }]
        : [{ title: 'InternalException', detail: 'Traceback: private data' }]
      return route.fulfill({ status, json: { errors } })
    })
    await page.getByRole('button', { name: 'Save' }).click()
    await expect(page.getByText(message)).toBeVisible()
    await expect(name).toHaveValue('Changed name')
    await expect(page.locator('body')).not.toContainText(/Traceback|private data|InternalException/)
  })
}

test('RPC notification prefers the public detail', async ({ page }) => {
  // Use a separate draft so the successful submit test can run concurrently.
  const response = await page.request.post('/api/Order', {
    headers: { 'Content-Type': 'application/vnd.api+json' },
    data: { data: { type: 'Order', attributes: { description: 'RPC test', customer_id: 1 } } },
  })
  expect(response.ok()).toBeTruthy()
  const { data } = await response.json()
  await page.route(`**/api/Order/${data.id}/submit`, route => route.fulfill({
    status: 409, json: { errors: [{ title: 'Conflict', detail: 'Add a shipping address.' }] },
  }))
  await page.goto(`/#/Order/${data.id}/show`)
  await page.getByRole('button', { name: 'Submit order' }).click()
  await expect(page.getByText('Add a shipping address.', { exact: true })).toBeVisible()
})

test('forbidden reads report permissions instead of a missing record', async ({ page }) => {
  await page.route(/\/api\/Customer\/1(\?.*)?$/, route => route.fulfill({
    status: 403, json: { errors: [{ title: 'Private diagnostic' }] },
  }))
  await page.goto('/#/Customer/1/show')
  await expect(page.getByText('You do not have permission to do that.')).toBeVisible()
  await expect(page.locator('body')).not.toContainText('Private diagnostic')
})

test('relationship pointer identifies the foreign-key input', async ({ page }) => {
  await page.goto('/#/Order/create')
  await page.getByLabel('Description').fill('Special delivery')
  await page.getByRole('combobox').click()
  await page.getByRole('option', { name: 'Ada Reed' }).click()
  await page.route('**/api/Order', route => route.fulfill({
    status: 422, json: { errors: [{
      detail: 'Customer is inactive.', source: { pointer: '/data/relationships/customer/data/id' },
    }] },
  }))
  await page.getByRole('button', { name: 'Save' }).click()
  await expect(page.getByText('Customer is inactive.')).toBeVisible()
  await expect(page.getByRole('combobox')).toHaveAttribute('aria-invalid', 'true')
  await expect(page.getByLabel('Description')).toHaveValue('Special delivery')
})
