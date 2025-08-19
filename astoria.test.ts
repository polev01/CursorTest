import { test, expect } from '@playwright/test';
import * as dotenv from 'dotenv';
dotenv.config();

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

  test('Download Workbench EXE file', async ({ page, context, browserName }) => {
    await page.goto(BASE_URL);
    // Listen for download event
    const [download] = await Promise.all([
      page.waitForEvent('download'),
      page.getByText('Download Workbench').click()
    ]);
    // Check that the file is an EXE
    const suggestedFilename = download.suggestedFilename();
    expect(suggestedFilename.endsWith('.exe')).toBeTruthy();
    // Optionally, save the file and check its existence
    // const filePath = await download.path();
    // expect(filePath).not.toBeNull();
  });

  test('Launch Reviewer navigation and login form with credentials from .env', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.getByText('Launch Reviewer').click();
    await expect(page).toHaveURL(/showJobs=true/);
    await expect(page.getByLabel('Username')).toBeVisible();
    await expect(page.getByLabel('Password')).toBeVisible();
    await expect(page.getByText('Log In')).toBeVisible();
    await expect(page.getByText('Forgot password?')).toBeVisible();
    await expect(page.getByText('Create an account')).toBeVisible();

    // Use credentials from .env
    const username = process.env.USER;
    const password = process.env.PASSWORD;
    await page.getByLabel('Username').fill(username || '');
    await page.getByLabel('Password').fill(password || '');
    await page.getByText('Log In').click();

    // Debug: wait for navigation or error message
    await page.waitForTimeout(2000);
    // Check for a post-login element (update selector as needed)
    // Example: check for 'Log Out' button or user profile
    const isLoggedIn = await page.locator('text=Log Out').isVisible().catch(() => false);
    if (!isLoggedIn) {
      // Print page content for debugging
      console.log(await page.content());
    }
    expect(isLoggedIn).toBeTruthy();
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
