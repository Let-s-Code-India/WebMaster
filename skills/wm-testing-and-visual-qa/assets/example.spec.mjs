// Example end-to-end checks for a marketing or app site (copy to ./e2e and adapt names, routes and copy).
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test.describe('home page', () => {
  test('has exactly one h1, a primary action and a skip link', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByRole('heading', { level: 1 })).toHaveCount(1);
    await expect(page.getByRole('link', { name: /skip to (main )?content/i })).toHaveCount(1);
    await expect(page.getByRole('link', { name: /contact|book|start/i }).first()).toBeVisible();
  });

  test('does not overflow horizontally on a phone', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 800 });
    await page.goto('/');
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
    expect(overflow).toBe(false);
  });

  test('passes automated accessibility checks (WCAG 2.2 AA tags)', async ({ page }) => {
    await page.goto('/');
    const results = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag22aa']).analyze();
    expect(results.violations, JSON.stringify(results.violations.map((v) => v.id))).toEqual([]);
  });

  test('keyboard users can reach the main navigation and see focus', async ({ page }) => {
    await page.goto('/');
    await page.keyboard.press('Tab');
    const focused = page.locator(':focus');
    await expect(focused).toBeVisible();
  });

  test('respects reduced motion (no running animations)', async ({ browser }) => {
    const ctx = await browser.newContext({ reducedMotion: 'reduce' });
    const page = await ctx.newPage();
    await page.goto('/');
    const running = await page.evaluate(() => document.getAnimations().filter((a) => a.playState === 'running' && a.effect && a.effect.getTiming().iterations === Infinity).length);
    expect(running).toBe(0);
    await ctx.close();
  });
});

test.describe('contact form', () => {
  test('shows field errors for empty submit and keeps input on failure', async ({ page }) => {
    await page.goto('/contact');
    await page.getByRole('button', { name: /send/i }).click();
    await expect(page.getByText(/required|enter a valid/i).first()).toBeVisible();
    await page.getByLabel(/name/i).fill('Asha');
    await page.getByRole('button', { name: /send/i }).click();
    await expect(page.getByLabel(/name/i)).toHaveValue('Asha');
  });
});
