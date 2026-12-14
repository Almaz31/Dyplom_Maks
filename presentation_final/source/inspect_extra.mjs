import {chromium} from '../../frontend/node_modules/playwright/index.mjs';
import {writeFile} from 'node:fs/promises';
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:2560,height:1440}}); const log=[];
for(const view of ['comparison','hazards']){
 await p.goto('http://127.0.0.1:8002/?page=analytics&a_source=nasa&a_location=country%3AUKR&a_view='+view); await p.waitForTimeout(2000);
 await p.getByRole('button',{name:'Розрахувати',exact:true}).click(); await p.waitForTimeout(2500);
 await p.screenshot({path:`presentation_final/screenshots/${view}-calculated.png`,fullPage:true});
 log.push({view,text:await p.locator('body').innerText()});
}
await p.goto('http://127.0.0.1:8002/?page=disasters&scope=world'); await p.waitForTimeout(3000);
await p.getByLabel('Початковий рік катастроф світу').selectOption('2000'); await p.waitForTimeout(2500);
const c=p.locator('canvas'); await c.focus();
for(const [name,key,n] of [['europe','ArrowUp',3],['asia','ArrowLeft',7]]){
 for(let i=0;i<n;i++) await c.press(key); await p.waitForTimeout(500);
 await p.locator('.world-hero').screenshot({path:`presentation_final/screenshots/globe-${name}.png`});
}
await p.goto('http://127.0.0.1:8002/?page=analytics&analysis=time-series'); await p.waitForTimeout(3000);
log.push({view:'time-series',text:await p.locator('body').innerText()});
await p.screenshot({path:'presentation_final/screenshots/time-series.png',fullPage:true});
await writeFile('presentation_final/source/extra-inspection.json',JSON.stringify(log,null,2)); await b.close();
