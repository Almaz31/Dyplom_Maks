import {chromium} from '../../frontend/node_modules/playwright/index.mjs';
import {mkdir,writeFile} from 'node:fs/promises';
await mkdir('presentation_redesign_v2/assets',{recursive:true});
const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:3});
await p.goto('http://127.0.0.1:8002/?page=disasters&scope=world');
await p.getByLabel('Початковий рік катастроф світу').selectOption('2000');
await p.waitForFunction(()=>document.querySelector('.world-latest strong')?.textContent==='6221');
await p.waitForTimeout(2000);
const canvas=p.locator('.globe-view canvas');
await canvas.focus(); await canvas.press('ArrowUp');
for(const [name,key,n] of [['earth-europe','ArrowUp',2],['earth-asia','ArrowLeft',6]]){
 for(let i=0;i<n;i++) await canvas.press(key);
 await p.waitForTimeout(400);
 // Capture the genuine canvas buffer, retaining its transparency and all data.
 const url=await canvas.evaluate(c=>c.toDataURL('image/png'));
 await writeFile(`presentation_redesign_v2/assets/${name}.png`,Buffer.from(url.split(',')[1],'base64'));
}
await p.screenshot({path:'presentation_redesign_v2/assets/product-full.png',fullPage:true});
await p.locator('.world-hero').screenshot({path:'presentation_redesign_v2/assets/product-hero.png'});
await writeFile('presentation_redesign_v2/source/capture.json',JSON.stringify({url:p.url(),viewport:{width:1920,height:1080},deviceScaleFactor:3,events:6221,locations:29864,notes:'Canvas buffers from the unchanged running application; transparency retained. No data or UI text edited.'},null,2));
await b.close();
