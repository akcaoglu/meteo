const {chromium}=require("playwright");
const assert=require("node:assert/strict");
(async()=>{const browser=await chromium.launch({headless:true});try{
for(const width of [320,390,768,1440]){
 const page=await browser.newPage({viewport:{width,height:900}});const errors=[];page.on("pageerror",e=>errors.push(e.message));
 await page.route("https://raw.githubusercontent.com/akcaoglu/meteo/main/data/live/**",r=>r.fulfill({json:{schema:1,observations:r.request().url().includes("latest.json")?[{kind:"station_observation",station:"LTAC",source:"awc",observed_at:new Date(Date.now()-60000).toISOString(),temperature_c:2,condition:"Parçalı bulutlu",humidity_percent:85,wind_kmh:7}]:[]}}));
 await page.goto("http://127.0.0.1:8765/");await page.waitForSelector(".day");await page.waitForSelector(".current-main strong");assert.equal(await page.locator(".day").count(),7);assert.equal(await page.locator("#week-chart svg text").filter({hasText:/^\d+ \d+$/}).count(),0);const allColors=await page.evaluate(()=>getComputedStyle(document.documentElement).getPropertyValue("--accent").trim());assert.notEqual(allColors,"#056c76");assert.equal(await page.locator(".current-main strong").textContent(),"2°C");assert.match(await page.locator("#current-body").textContent(),/Esenboğa/);
 for(const theme of ["light","dark"]){await page.selectOption("#theme",theme);const size=await page.evaluate(()=>({scroll:document.documentElement.scrollWidth,width:innerWidth}));assert.ok(size.scroll<=size.width+1,JSON.stringify(size));}
 await page.locator(".day").nth(2).click();assert.equal(await page.locator(".day").nth(2).getAttribute("aria-pressed"),"true");await page.selectOption("#lab-lead","3");await page.selectOption("#lab-field","tmin");assert.deepEqual(errors,[]);console.log("Passed viewport",width);await page.close();
}
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});
