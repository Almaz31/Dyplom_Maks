import {chromium} from '../frontend/node_modules/playwright/index.mjs';
import {mkdir, writeFile} from 'node:fs/promises';
const out = new URL('../docs/presentation/revised-assets/', import.meta.url);
await mkdir(out,{recursive:true});
const browser=await chromium.launch({headless:true});
const page=await browser.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1});
const log=[];
for(const view of ['climate','statistics','forecast']) {
 await page.goto(`http://127.0.0.1:8002/?page=analytics&a_source=nasa&a_location=country%3AUKR&a_view=${view}`);
 if(view==='forecast') await page.getByRole('button',{name:'Розрахувати',exact:true}).click();
 await page.locator('.analysis-chart .recharts-surface').first().waitFor({timeout:60000});
 await page.waitForTimeout(1500);
 await page.screenshot({path:new URL(`${view}-full.png`,out).pathname.replace(/^\/(\w:)/,'$1'),fullPage:true});
 const charts=page.locator('.analysis-chart');
 for(let i=0;i<Math.min(await charts.count(),3);i++) {
  await charts.nth(i).screenshot({path:new URL(`${view}-${i}.png`,out).pathname.replace(/^\/(\w:)/,'$1')});
 }
 log.push({view,url:page.url(),charts:await charts.count(),capturedAt:new Date().toISOString()});
}
await writeFile(new URL('capture.json',out),JSON.stringify(log,null,2));
await browser.close();
