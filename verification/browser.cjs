// Layout, interaction and WCAG checks of all pages at four widths, both themes.
const {chromium}=require("playwright"),assert=require("node:assert/strict");
const {AxeBuilder}=require("@axe-core/playwright");
const base=process.env.BASE||"http://127.0.0.1:8765/",exe=process.env.CHROME;
const live=()=>({schema:1,observations:[{kind:"station_observation",station:"LTAC",source:"awc",observed_at:new Date(Date.now()-60000).toISOString(),temperature_c:-2,condition:"Parçalı bulutlu",humidity_percent:85,wind_kmh:7}]});
const backup=()=>{const today=new Date().toLocaleDateString("sv-SE",{timeZone:"Europe/Istanbul"});return {timezone:"Europe/Istanbul",utc_offset_seconds:10800,daily_units:{temperature_2m_min:"°C",temperature_2m_max:"°C",precipitation_sum:"mm"},daily:{time:Array.from({length:7},(_,i)=>new Date(Date.parse(today+"T00:00:00Z")+i*864e5).toISOString().slice(0,10)),temperature_2m_min:Array(7).fill(-2),temperature_2m_max:Array(7).fill(4),precipitation_sum:Array(7).fill(0)}}};
(async()=>{
 const browser=await chromium.launch(exe?{executablePath:exe,args:["--no-sandbox"]}:{});
 try{for(const theme of ["light","dark"])for(const width of [320,390,768,1280]){
  const context=await browser.newContext({viewport:{width,height:900},colorScheme:theme}),page=await context.newPage(),errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.route("https://raw.githubusercontent.com/**",r=>r.fulfill({json:live()}));await page.route("https://api.open-meteo.com/**",r=>r.fulfill({json:backup()}));
  const check=async name=>{
   const s=await page.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);assert.ok(s[0]<=s[1]+1,`${name} overflows at ${width}: ${s}`);
   const small=await page.evaluate(()=>[...document.querySelectorAll("button,select,summary,nav a")].filter(x=>x.offsetParent&&x.getBoundingClientRect().height<43.5).map(x=>x.textContent.trim().slice(0,30)));assert.deepEqual(small,[],"small targets");
   const a=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]).analyze();assert.deepEqual(a.violations.map(v=>v.id+": "+v.nodes.slice(0,3).map(n=>n.target+" "+(n.any[0]?.message||"")).join(" | ")),[],name);
   if(process.env.SHOTS)await page.screenshot({path:`${process.env.SHOTS}/${name}-${width}-${theme}.png`,fullPage:true});
  };
  await page.goto(base);await page.waitForSelector(".day");await page.waitForSelector(".live-now strong");
  const n=await page.locator(".day").count();assert.ok(n===7||n===8,"days "+n);assert.equal(await page.locator(".live-now strong").textContent(),"−2°");
  await page.locator(".day summary").nth(1).focus();await page.keyboard.press("Enter");assert.ok(await page.locator(".day").nth(1).evaluate(x=>x.open),"keyboard opens a day");
  await page.locator("#places button").nth(1).click();assert.match(await page.locator("h1").textContent(),/Ankara Bölge/);assert.equal(await page.locator("#places [aria-pressed=true]").count(),1);await page.locator(".day summary").nth(1).click();await check("tahmin");
  await page.goto(base+"dogruluk.html");await page.waitForSelector("#error-chart circle");await page.locator("#fields button").nth(1).click();assert.match(await page.locator("#claim").textContent(),/en yüksek/);
  await page.evaluate(()=>document.querySelectorAll("main section:last-of-type details").forEach(d=>d.open=true));await page.waitForTimeout(100);await check("dogruluk");
  await page.goto(base+"arsiv.html");await page.waitForSelector(".reports li");await check("arsiv");await page.locator(".reports a").first().click();await page.waitForSelector(".day");
  await page.goto(base+"#performance");await page.waitForURL(/dogruluk/);
  // Data may arrive from cache before a slow script: nothing may depend on luck.
  await page.route("**/backup.js*",async r=>{await new Promise(f=>setTimeout(f,600));await r.continue()});await page.goto(base);await page.waitForSelector(".day");await page.waitForTimeout(700);assert.doesNotMatch(await page.locator("#summary").textContent(),/yüklenemedi/);assert.ok(await page.locator("#forecast").isVisible());
  assert.deepEqual(errors,[]);console.log("Passed",theme,width);await context.close();
 }}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
