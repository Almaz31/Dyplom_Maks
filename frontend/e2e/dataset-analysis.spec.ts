import { test, expect } from '@playwright/test';

test('ERA5 is the initial dataset and an uploaded station dataset drives every analysis', async ({ page, request }) => {
  const errors: string[] = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto('/?page=analytics');
  await expect(page.getByLabel('Аналітичне джерело')).toHaveValue('era5');
  await expect(page.locator('.result-summary')).toContainText('ECMWF ERA5', { timeout: 15000 });

  const name = `Власні спостереження ${Date.now()}`;
  const lines = ['observation_day;area_name;station_value'];
  for (const day = new Date('2010-01-01T00:00:00Z'); day < new Date('2016-01-01T00:00:00Z'); day.setUTCDate(day.getUTCDate()+1)) {
    lines.push(`${day.toISOString().slice(0, 10)};UA-46;${10+.2*(day.getUTCFullYear()-2010)+day.getUTCMonth()}`);
  }
  const uploaded = await request.post('/api/uploads', { multipart: { file: {
    name: 'independent-station.csv', mimeType: 'text/csv', buffer: Buffer.from(lines.join('\n')),
  } } });
  expect(uploaded.ok()).toBeTruthy();
  const { token } = await uploaded.json();
  const committed = await request.post(`/api/uploads/${token}/commit`, { data: {
    name, source: 'Власна метеостанція',
    mapping: { date: 'observation_day', region: 'area_name', temperature: 'station_value' },
  } });
  expect(committed.ok()).toBeTruthy();
  const { id } = await committed.json();
  await page.goto('/?page=datasets');
  const row = page.locator('.dataset-row').filter({ has: page.getByRole('heading', { name, exact: true }) });
  await row.getByRole('button', { name: 'Аналізувати', exact: true }).click();
  await expect(page.getByLabel('Аналітичне джерело')).toHaveValue(`dataset:${id}`);
  await expect(page.locator('.result-summary')).toContainText('Описова статистика: Температура');
  await expect(page.locator('.result-summary')).toContainText('Власна метеостанція');
  await expect(page.getByRole('heading', { name: 'Розподіл: Температура' })).toBeVisible();

  await page.getByRole('button', { name: 'Складові ряду', exact: true }).click();
  await expect(page.getByLabel('Джерело часового ряду')).toHaveValue(`dataset:${id}`);
  await page.getByRole('button', { name: 'Розрахувати розклад', exact: true }).click();
  await expect(page.getByText('72 із 72 повних місяців.', { exact: false })).toBeVisible();
  await expect(page.locator('.analysis-report')).toContainText('Власна метеостанція');

  await page.getByRole('button', { name: 'Прогноз', exact: true }).click();
  const forecastResponse = page.waitForResponse(r => r.url().endsWith('/api/analytics/forecast'));
  await page.getByRole('button', { name: 'Розрахувати', exact: true }).click();
  const response = await forecastResponse;
  expect(response.ok()).toBeTruthy();
  expect(response.request().postDataJSON()).toMatchObject({ source: `dataset:${id}`, method: 'arima' });
  await expect(page.getByRole('heading', { name: 'Часове розділення даних' })).toBeVisible();
  expect(errors).toEqual([]);
});
