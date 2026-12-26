# Playwright patterns

Templates are in `assets/`. Check the current Playwright documentation for API changes.

## Contents
1. Stable locators
2. Reusing authentication
3. Network control
4. Accessibility scans
5. Visual comparisons
6. Mobile and engine projects
7. Debugging
8. Continuous integration

## 1. Stable locators

Prefer `getByRole('button', { name: 'Pay now' })`, `getByLabel('Email')`, `getByText`, `getByTestId` as a last resort. A test that finds elements by role fails when the accessibility tree breaks, which is useful.

## 2. Reusing authentication

```js
// global-setup: log in once and save state
await page.goto('/login');
await page.getByLabel('Email').fill(process.env.E2E_EMAIL);
await page.getByLabel('Password').fill(process.env.E2E_PASSWORD);
await page.getByRole('button', { name: 'Log in' }).click();
await page.context().storageState({ path: 'e2e/.auth/user.json' });
// project config: use: { storageState: 'e2e/.auth/user.json' }
```

Use dedicated test accounts; never real customer data; keep the state file out of git.

## 3. Network control

```js
await page.route('**/api/pricing', (route) => route.fulfill({ json: { plans: [] } }));        // empty state
await page.route('**/api/orders', (route) => route.fulfill({ status: 500, json: { title: 'Server error' } }));   // error state
await page.route(/analytics|doubleclick/, (route) => route.abort());                           // block third parties
```

Mock third parties and failure modes; test real APIs in integration tests.

## 4. Accessibility scans

```js
const results = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag22aa']).analyze();
expect(results.violations).toEqual([]);
```

Scan key pages in each state (menu open, dialog open, error state). Automation finds only part of the issues.

## 5. Visual comparisons

```js
await expect(page).toHaveScreenshot('home-375.png', { fullPage: true, maxDiffPixelRatio: 0.005, animations: 'disabled' });
```

Disable animations, mask dynamic content (`mask: [page.locator('.timestamp')]`), use consistent fonts and run on one platform in CI to avoid rendering differences. Update snapshots deliberately and review the diff.

## 6. Mobile and engine projects

Use `devices['Pixel 7']` and `devices['iPhone 14']` plus Desktop Chrome and Desktop Safari projects. Treat WebKit results as a strong signal for Safari but not a replacement for a real device.

## 7. Debugging

`./node_modules/.bin/playwright test --ui`, `--debug`, trace viewer (`./node_modules/.bin/playwright show-trace trace.zip`), `page.pause()`, `console` and `pageerror` listeners, and `await page.screenshot({ path })` at suspect points.

## 8. Continuous integration

Install browsers in CI (`./node_modules/.bin/playwright install --with-deps`), run against a preview or a local server started by `webServer`, retry flaky tests twice at most, upload the HTML report and traces as artifacts, and fail the build on regressions in accessibility and key journeys.
