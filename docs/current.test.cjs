const assert=require("node:assert/strict"),{normalize,parseIemCsv}=require("./current.js");
const now=Date.UTC(2026,11,13,16,30),o={kind:"station_observation",station:"LTAC",source:"awc",observed_at:new Date(now-60000).toISOString(),temperature_c:2};
const payload=(...observations)=>({schema:1,observations});
assert.equal(normalize(payload(o),now).temperature_c,2);
assert.throws(()=>normalize(payload(o),now+91*60000));
assert.throws(()=>normalize(payload({...o,temperature_c:null}),now));
assert.throws(()=>normalize(payload({...o,kind:"model"}),now));
assert.throws(()=>normalize(payload({...o,station:"local",source:"local"}),now));
assert.equal(normalize(payload(o,{...o,station:"local",source:"local",time_verified:true}),now).station,"local");
console.log("Real observation checks passed");

const csv="station,valid,tmpc,dwpc,sknt,wxcodes,skyc1\nLTAC,2026-12-13 16:20,2,0,5,M,BKN\nLTAD,2026-12-13 14:20,4,M,M,M,M\nLTAC,2026-12-13 16:25,M,0,5,M,BKN";
const live=parseIemCsv(csv,now);assert.equal(live.length,1);assert.equal(live[0].temperature_c,2);assert.equal(live[0].condition,"Çok bulutlu");assert.equal(live[0].wind_kmh,9.3);
assert.equal(parseIemCsv(csv+"\nLTAC,2026-12-13 16:20,3,0,5,M,BKN",now).length,0);
