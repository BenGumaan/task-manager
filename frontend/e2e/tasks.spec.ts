import { expect, test } from '@playwright/test'

import { addTask, registerNewUser } from './helpers.ts'

test('a new user can create, finish and delete a task', async ({ page }) => {
  await registerNewUser(page)
  await expect(page.getByText('You have no tasks yet.')).toBeVisible()

  await addTask(page, 'Buy milk')

  const status = page.getByLabel('Status of Buy milk')
  await status.selectOption('Done')
  // The page shows "Done" only after the server has answered, so it is safe to reload now.
  await expect(status).toHaveValue('done')
  await page.reload() // Now the data comes from the database, not from the memory of the page.
  await expect(status).toHaveValue('done')

  page.once('dialog', (dialog) => void dialog.accept()) // Click OK in "Delete ...?"
  await page.getByRole('button', { name: 'Delete Buy milk' }).click()
  await expect(page.getByText('You have no tasks yet.')).toBeVisible()
})
