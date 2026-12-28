// Cloudflare Worker: starts the METEO workflows on time.
// Secret GITHUB_TOKEN: fine-grained token, only akcaoglu/meteo, Actions read+write.
const API="https://api.github.com/repos/akcaoglu/meteo/actions/workflows/";
async function start(env,file){
 const r=await fetch(API+file+"/dispatches",{method:"POST",headers:{Authorization:"Bearer "+env.GITHUB_TOKEN,Accept:"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"meteo-scheduler"},body:JSON.stringify({ref:"main"})});
 if(!r.ok)throw Error(file+" "+r.status);
}
export default {
 async scheduled(event,env){await start(env,event.cron==="12 3 * * *"?"reference.yml":"live.yml")},
 async fetch(){return new Response("METEO scheduler")}
};
