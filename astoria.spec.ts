import { test, expect } from '@playwright/test';

const BASE_URL = 'https://test.astoriaondemand.com/';

test.describe('Astoria OnDemand Main Functionality', () => {
  test('Landing page loads and main links are present', async ({ page }) => {
    await page.goto(BASE_URL);
    await expect(page).toHaveTitle(/Welcome to Astoria/);
    await expect(page.getByText('Open Workbench')).toBeVisible();
    await expect(page.getByText('Launch Reviewer')).toBeVisible();
    await expect(page.getByText('Open Report Editor')).toBeVisible();
    await expect(page.getByText('New User Registration')).toBeVisible();
    await expect(page.getByText('Support')).toBeVisible();
  });

  test('Open Workbench navigation', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.getByText('Open Workbench').click();
    await expect(page).toHaveURL(/runWorkbench/);
    // Add more assertions for Workbench features if needed
  });

  test('Launch Reviewer navigation and login form', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.getByText('Launch Reviewer').click();
    await expect(page).toHaveURL(/showJobs=true/);
    await expect(page.getByLabel('Username')).toBeVisible();
    await expect(page.getByLabel('Password')).toBeVisible();
    await expect(page.getByText('Log In')).toBeVisible();
    await expect(page.getByText('Forgot password?')).toBeVisible();
    await expect(page.getByText('Create an account')).toBeVisible();
    // Login tests can be added if credentials are available
  });

  test('Open Report Editor navigation', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.getByText('Open Report Editor').click();
    await expect(page).toHaveURL(/Report/);
    // Add more assertions for Report Editor features if needed
  });

  test('New User Registration navigation and form', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.getByText('New User Registration').click();
    await expect(page).toHaveURL(/Job_Register/);
    // Add form field assertions and registration tests if needed
  });

  test('Support link redirects', async ({ page }) => {
    await page.goto(BASE_URL);
    const [newPage] = await Promise.all([
      page.waitForEvent('popup'),
      page.getByText('Support').click()
    ]);
    await expect(newPage).toHaveURL(/transperfect/);
  });
});
