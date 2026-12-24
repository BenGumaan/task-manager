import { expect, test } from '@playwright/test'

import { addTask, registerNewUser } from './helpers.ts'

test('a user finds their tasks again after logging out and in', async ({ page }) => {
  const user = await registerNewUser(page)
  await addTask(page, 'Call the dentist')

  await page.getByRole('button', { name: 'Log out' }).click()
  await expect(page.getByRole('heading', { name: 'Log in' })).toBeVisible()

  // Without a login, the task page sends the user to the login page.
  await page.goto('/')
  await expect(page).toHaveURL('/login')

  await page.getByLabel('Email').fill(user.email)
  await page.getByLabel('Password').fill(user.password)
  await page.getByRole('button', { name: 'Log in' }).click()
  await expect(page.getByRole('heading', { name: 'Call the dentist' })).toBeVisible()
})
