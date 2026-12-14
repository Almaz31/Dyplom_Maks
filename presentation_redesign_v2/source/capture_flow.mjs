import {chromium} from '../../frontend/node_modules/playwright/index.mjs';
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1920,height:1500},deviceScaleFactor:2});
await p.goto('http://127.0.0.1:8002/?page=analytics&a_source=nasa&a_location=country%3AUKR&a_start=2011-07&a_end=2012-06&a_view=climate');
await p.locator('.analysis-chart .recharts-surface').first().waitFor(); await p.waitForTimeout(1000);
const chart=await p.locator('.analysis-chart').first().boundingBox();
const heading=await p.getByRole('heading',{name:'Кліматичні аномалії',exact:true}).boundingBox();
await p.screenshot({path:'presentation_redesign_v2/assets/workflow.png',clip:{x:chart.x,y:heading.y,width:chart.width,height:chart.y+chart.height-heading.y}});
await b.close();
