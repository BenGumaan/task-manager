import { randomUUID } from 'node:crypto'

import { expect, type Page } from '@playwright/test'

/** Create a new account through the page. Every test has its own user, so tests cannot disturb each other. */
export async function registerNewUser(page: Page) {
  const user = { email: `e2e-${randomUUID()}@example.com`, password: 'e2e-only-password' }

  await page.goto('/register')
  await page.getByLabel('Email').fill(user.email)
  await page.getByLabel('Password').fill(user.password)
  await page.getByRole('button', { name: 'Create account' }).click()
  await expect(page.getByRole('heading', { name: 'My tasks' })).toBeVisible()

  return user
}

export async function addTask(page: Page, title: string) {
  await page.getByLabel('Title', { exact: true }).fill(title)
  await page.getByRole('button', { name: 'Add task' }).click()
  await expect(page.getByRole('heading', { name: title })).toBeVisible()
}
