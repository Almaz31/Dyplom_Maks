import { chromium } from '../frontend/node_modules/playwright-core/index.mjs';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = new URL('../docs/assets/library-icons/', import.meta.url);
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 128, height: 128 }, deviceScaleFactor: 2 });
  for (const name of ['react', 'typescript', 'vitejs', 'fastapi', 'python', 'numpy', 'scikitlearn', 'sqlite']) {
    const svg = fs.readFileSync(new URL(`${name}.svg`, root), 'utf8');
    await page.setContent(`<html><style>body{margin:0;padding:8px;background:white}svg{width:112px;height:112px}</style><body>${svg}</body></html>`);
    await page.screenshot({ path: fileURLToPath(new URL(`${name}.png`, root)) });
  }
} finally {
  await browser.close();
}
