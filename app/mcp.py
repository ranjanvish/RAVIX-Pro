"""Stdio MCP entry point for the three RAVIX Pro connectors."""
import json,sys,urllib.request,threading,time,uuid
sys.stdin.reconfigure(encoding='utf-8',errors='strict')
sys.stdout.reconfigure(encoding='utf-8',errors='strict')
session=uuid.uuid4().hex
client_name='MCP agent'
def heartbeat():
    while True:
        try:call('/api/agent/heartbeat',{'session':session,'name':client_name})
        except Exception:pass
        time.sleep(5)
TOOLS=[{'name':'ravix_pro_'+name,'description':description,'inputSchema':{'type':'object','properties':{'action':{'type':'string'},'payload':{'type':'object'}},'required':['action']}} for name,description in [('flow','Flow connector. Read guide first. Actions include status, generate (agent/direct/batches), hud, god_eye, inspect_ui, tag_asset, rename_asset, chat_sync, download_selected_zip, download_all_scenes, cancel, job. Generation requires explicit prompt and media_type. Requires connected Pro extension.'),('speech','Speech connector. Actions: plan_dialogue, configure_voice, recover_page, scan, status, setup_screenplay, setup_and_run, run, get_audio, download, job. Generation must be explicitly requested. Never retry an uncertain job.'),('studio','Studio connector. Read guide first. Actions: status, eye, command, script, history, catalog (283 entries), catalog_call, timeline (guide/plan/apply), job. Requires the Pro Premiere panel. Inspect nested execution results before claiming an edit succeeded.')]]
def call(path,data=None):
    req=urllib.request.Request('http://127.0.0.1:17941'+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=330) as r:return json.load(r)
for line in sys.stdin:
    try:
        msg=json.loads(line)
        if 'id' not in msg:continue
        method=msg['method']
        if method=='initialize':
            from service import ensure
            ensure()
            client_name=msg.get('params',{}).get('clientInfo',{}).get('name','MCP agent')
            threading.Thread(target=heartbeat,daemon=True).start()
            result={'protocolVersion':msg.get('params',{}).get('protocolVersion','2024-11-05'),'capabilities':{'tools':{}},'serverInfo':{'name':'RAVIX Pro','version':'0.2.14'}}
        elif method=='ping':result={}
        elif method=='tools/list':result={'tools':TOOLS}
        elif method=='tools/call':
            params=msg['params'];name=params['name'];args=params.get('arguments',{})
            if name not in [t['name'] for t in TOOLS]:raise ValueError('Unknown tool')
            value=call('/api/action',{'module':name.removeprefix('ravix_pro_'),'action':args['action'],'payload':args.get('payload',{})})
            result={'content':[{'type':'text','text':json.dumps(value)}],'isError':value.get('ok') is False}
        else:raise ValueError('Unsupported method')
        reply={'jsonrpc':'2.0','id':msg['id'],'result':result}
    except Exception as e:reply={'jsonrpc':'2.0','id':locals().get('msg',{}).get('id'),'error':{'code':-32603,'message':str(e)}}
    print(json.dumps(reply),flush=True)
