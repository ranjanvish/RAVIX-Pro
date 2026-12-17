'use strict';
const fs=require('node:fs');
async function main(args){
 const [cmd='help',name,file]=args;
 if(['help','--help'].includes(cmd)){console.log('RAVIX Pro Speech: status | job <id> | enqueue <action> [payload.json]');return;}
 const action=cmd==='enqueue'?name:cmd;
 const allowed=['status','job','scan','setup_screenplay','setup_and_run','run','get_audio','download','plan_dialogue','configure_voice','recover_page'];
 if(!allowed.includes(action))throw Error('Unsupported action');
 const payload=cmd==='job'?{job_id:name}:file?JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,'')):{};
 const response=await fetch('http://127.0.0.1:17941/api/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({module:'speech',action,payload}),signal:AbortSignal.timeout(15000)});
 const result=await response.json();console.log(JSON.stringify(result));if(!response.ok||result.ok===false)process.exitCode=1;
}
module.exports={main};if(require.main===module)main(process.argv.slice(2)).catch(e=>{console.error(e.message+'; inspect existing receipts before retrying.');process.exitCode=1;});
