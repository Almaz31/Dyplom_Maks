import {chromium} from '../../frontend/node_modules/playwright/index.mjs';
import {writeFile,mkdir} from 'node:fs/promises';
import path from 'node:path';
const out=path.resolve('presentation_final/screenshots');
await mkdir(out,{recursive:true});
const browser=await chromium.launch({headless:true});
const page=await browser.newPage({viewport:{width:2560,height:1440},deviceScaleFactor:1});
const log=[];
async function capture(name,query,action){
 await page.goto('http://127.0.0.1:8002/?'+query);
 await page.waitForTimeout(2500);
 if(action) await action();
 await page.waitForTimeout(1500);
 await page.screenshot({path:path.join(out,name+'.png'),fullPage:true});
 const charts=page.locator('.analysis-chart');
 const titles=[];
 for(let i=0;i<await charts.count();i++){
  const title=(await charts.nth(i).innerText()).split('\n')[0];titles.push(title);
  await charts.nth(i).screenshot({path:path.join(out,`${name}-chart-${i}.png`)});
 }
 if(await page.locator('.world-hero').count()) await page.locator('.world-hero').screenshot({path:path.join(out,name+'-hero.png')});
 log.push({name,url:page.url(),titles,text:(await page.locator('body').innerText()).slice(0,13000),errors:await page.locator('[role=alert]').allTextContents()});
 console.log(name,JSON.stringify(titles));
}
if(!process.argv.includes('--targeted')){
await capture('home','page=home');
await capture('globe','page=disasters&scope=world',async()=>{
 await page.getByLabel('Початковий рік катастроф світу').selectOption('2000');
 await page.waitForTimeout(3000);
});
await capture('weather','page=explore&scope=world');
await capture('datasets','page=datasets');
await capture('disasters','page=disasters&scope=ukraine');
const base='page=analytics&a_source=nasa&a_location=country%3AUKR&a_start=2000-01&a_end=2025-12';
for(const view of ['climate','history','statistics','forecast','comparison','hazards']){
 await capture(view,base+'&a_view='+view,async()=>{
  if(view==='forecast') await page.getByRole('button',{name:'Розрахувати',exact:true}).click();
  await page.waitForTimeout(2000);
 });
}
}
for(const [name,start,end,metric] of [['cold','2011-07','2012-06','temperature'],['hot','2024-07','2025-06','temperature'],['rain','2023-01','2023-12','precipitation']]){
 await capture(name,`page=analytics&a_source=nasa&a_location=country%3AUKR&a_start=${start}&a_end=${end}&a_metric=${metric}&a_view=climate`);
}
await writeFile('presentation_final/source/'+(process.argv.includes('--targeted')?'capture-targeted.json':'capture.json'),JSON.stringify(log,null,2));
await browser.close();
