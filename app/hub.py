"""RAVIX Pro: isolated three-connector hub. Development preview."""
import argparse,json,time,uuid,threading,queue,urllib.request,urllib.parse,base64,os,sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
ROOT=Path(__file__).resolve().parents[1]
PORT=17941
lock=threading.RLock()
jobs={}; controls=queue.Queue(); studio=queue.Queue(); presence={}; eye={}; agents={}
STATE=Path(os.environ.get('RAVIX_PRO_STATE',str(Path(os.environ.get('LOCALAPPDATA',str(ROOT)))/'RAVIX Pro')));STATE.mkdir(parents=True,exist_ok=True)
RECEIPTS=STATE/'jobs.json'
if RECEIPTS.exists():
    jobs.update(json.loads(RECEIPTS.read_text(encoding='utf-8')))
    for j in jobs.values():
        if j['status'] in ('queued','dispatched','running'):j.update(status='needs_review',message='Hub restarted; inspect the extension before retrying.')
def save():
    with lock:
        temp=RECEIPTS.with_suffix('.tmp');temp.write_text(json.dumps(jobs,ensure_ascii=False),encoding='utf-8');temp.replace(RECEIPTS)

def request(path,data=None):
    req=urllib.request.Request('http://127.0.0.1:17942'+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=10) as r:return json.load(r)

def action(module,name,payload):
    if module=='speech':
        if name=='status':
            value=request('/status');eye['speech']=value.get('client',{});return value
        if name=='job':return request('/job/'+urllib.parse.quote(payload['job_id']))
        return request('/enqueue',{'action':name,'payload':payload})
    if module not in ('flow','studio'):raise ValueError('Unknown connector')
    if name=='job':return jobs[payload['job_id']]
    if payload.get('request_id'):
        existing=next((j for j in jobs.values() if j.get('request_id')==payload['request_id']),None)
        if existing:return existing
    if time.time()-presence.get(module,{}).get('seen',0)>15:raise ValueError(module+' extension is disconnected')
    ident=uuid.uuid4().hex
    job={'ok':True,'id':ident,'runId':ident,'status':'queued','module':module,'created':time.time(),'files':[],'request_id':payload.get('request_id')}
    if module=='flow' and name=='generate':
        if payload.get('media_type') not in ('image','video') or not payload.get('prompt'):raise ValueError('prompt and media_type are required')
        job.update(prompt=payload['prompt'],prompts=[payload['prompt']],mediaType=payload['media_type'],aspectRatio=payload.get('aspect_ratio','16:9'),mode='agent',projectName='RAVIX Pro',sceneId='',timecode='')
    elif module=='flow':
        controls.put({'type':'super_action','actionId':ident,'action':name,'arguments':payload})
    else:
        studio.put({'has_command':True,'command_id':ident,'endpoint':'/premiere_eye' if name=='eye' else '/premiere_instant','payload':payload})
    jobs[ident]=job
    save()
    return job

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,data,status=200):
        raw=json.dumps(data,ensure_ascii=False).encode(); self.send_response(status)
        self.send_header('Content-Type','application/json'); self.send_header('Access-Control-Allow-Origin','*');self.end_headers();self.wfile.write(raw)
    def do_OPTIONS(self):
        self.send_response(204); self.send_header('Access-Control-Allow-Origin','*');self.send_header('Access-Control-Allow-Headers','Content-Type');self.send_header('Access-Control-Allow-Methods','GET, POST, OPTIONS');self.end_headers()
    def do_GET(self):self.route()
    def do_POST(self):self.route()
    def route(self):
        try:
            origin=self.headers.get('Origin','')
            if origin and not (origin in (f'http://127.0.0.1:{PORT}','null','file://') or origin.startswith(('chrome-extension://','moz-extension://'))):raise ValueError('Untrusted origin')
            if self.headers.get('Host','').split(':')[0] not in ('127.0.0.1','localhost'):raise ValueError('Invalid local host')
            parsed=urllib.parse.urlsplit(self.path); path=parsed.path; q=dict(urllib.parse.parse_qsl(parsed.query))
            if origin in ('null','file://') and not path.startswith(('/premiere_poll','/premiere_task_done','/premiere_heartbeat','/premiere_reset','/premiere_result','/cep_','/ravix_bin_sync','/status')):
                raise ValueError('Panel callbacks only')
            length=int(self.headers.get('Content-Length',0))
            if length>256*1024*1024:raise ValueError('Request too large')
            data=json.loads(self.rfile.read(length)) if length else {}
            if path=='/':
                raw=(ROOT/'ui'/'index.html').read_bytes(); self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(raw);return
            # Synchronous adapters must not hold the state lock while CEP posts results.
            routed=features.route(path,data,q,self.command)
            if routed is not None:return self.reply(routed)
            if path in ('/poll','/next','/claim','/runs/next') and q.get('wait'):
                deadline=time.monotonic()+2
                while time.monotonic()<deadline and not any(j['status']=='queued' and 'prompt' in j for j in jobs.values()):time.sleep(.1)
            with lock:
                if path=='/api/status':
                    result={'name':'RAVIX Pro','port':PORT,'agents':[v for v in agents.values() if time.time()-v['seen']<20],'version':'0.2.14','modules':{m:{**presence.get(m,{}),'connected':time.time()-presence.get(m,{}).get('seen',0)<15} for m in ('flow','studio')},'jobs':list(jobs.values())[-30:],'eye':eye}
                    try:
                        speech=features.speech_status();result['modules']['speech']={'connected':speech.get('extension_connected',False),'client':speech.get('client',{})}
                    except Exception:result['modules']['speech']={'connected':False}
                    return self.reply(result)
                if path=='/api/agent/heartbeat':
                    agents[data['session']]={'name':data.get('name','MCP agent'),'seen':time.time()};return self.reply({'ok':True})
                if path=='/api/action':return self.reply(action(data['module'],data['action'],data.get('payload',{})))
                if path in ('/heartbeat','/poll','/next','/claim','/runs/next'):
                    presence['flow']={**presence.get('flow',{}),**data,'seen':time.time()}
                    if path=='/heartbeat':return self.reply({'ok':True})
                    job=next((j for j in jobs.values() if j['module']=='flow' and j['status']=='queued' and 'prompt' in j),None)
                    if job:job['status']='dispatched';save()
                    return self.reply({'ok':True,'ready':True,'job':job,'run':job})
                if path=='/control_poll':return self.reply({'ok':True,'control':None if controls.empty() else controls.get_nowait()})
                if path in ('/job_status','/flow_get_job'):return self.reply(jobs.get(q.get('run_id',q.get('job_id','')),{'ok':False,'error':'Unknown job'}))
                if path=='/job_update':
                    j=jobs[data['runId']]
                    if data.get('base64Data'):
                        content=data.pop('base64Data');prefix,encoded=content.split(',',1)
                        suffix='.mp4' if 'video/' in prefix else '.png' if 'png' in prefix else '.webp' if 'webp' in prefix else '.jpg'
                        media=STATE/'media';media.mkdir(exist_ok=True)
                        target=media/(j['id']+'-'+uuid.uuid4().hex[:8]+suffix)
                        target.write_bytes(base64.b64decode(encoded,validate=True));data['filePath']=str(target)
                    if j.get('mediaType')=='video' and data.get('filePath') and Path(data['filePath']).suffix.lower() not in ('.mp4','.webm','.mov'):raise ValueError('Video job returned a thumbnail, not a video')
                    j.update(data)
                    if data.get('filePath'):j['files'].append(data['filePath'])
                    save();return self.reply({'ok':True,'filePath':data.get('filePath')})
                if path=='/flow_instant_action/result':
                    j=jobs[data['actionId']];j.update(result=data,status='completed' if data.get('ok') else 'failed');eye['flow']=data;save();return self.reply({'ok':True})
                if path in ('/update_hud','/god_eye_sync'):
                    eye['flow']=data;return self.reply({'ok':True})
                if path=='/cep_poll_command':
                    presence['studio']={'seen':time.time()};return self.reply({'has_command':False} if studio.empty() else studio.get_nowait())
                if path=='/cep_report_result':
                    ident=data['command_id'];jobs[ident].update(result=data,status='completed' if data.get('ok',False) else 'needs_review');eye['studio']=data;save();return self.reply({'ok':True})
                if path=='/ravix_bin_sync':
                    presence['studio']={'seen':time.time()};eye['studio']=data;return self.reply({'ok':True})
                if path=='/status':
                    current=presence.get('flow',{})
                    tab=time.time()-current.get('seen',0)<15 and current.get('flowTab') is True
                    return self.reply({'ok':True,'ready':True,'flowTab':tab,'hubVersion':'0.2.14','product':'RAVIX Pro','install_root':str(ROOT),'pid':os.getpid(),'state_root':str(STATE)})
                return self.reply({'ok':False,'error':'Unsupported endpoint: '+path},404)
        except Exception as e:self.reply({'ok':False,'error':str(e)},400)

sys.path.insert(0,str(Path(__file__).resolve().parent))
from features import Features
class _Globals:
    def __getattr__(self,name):return globals()[name]
features=Features(_Globals())
action=features.action
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=PORT);parser.add_argument('--no-speech',action='store_true');args=parser.parse_args();PORT=args.port
    if os.name=='nt':
        import ctypes
        ctypes.windll.kernel32.CreateMutexW.restype=ctypes.c_void_p
        mutex=ctypes.windll.kernel32.CreateMutexW(None,False,'Local\\RAVIX_Pro_Hub_'+str(PORT))
        if ctypes.windll.kernel32.GetLastError()==183:sys.exit(0)
    if not args.no_speech:
        import importlib.util
        os.environ['SPEECH_BRIDGE_DATA']=str(STATE/'speech')
        spec=importlib.util.spec_from_file_location('pro_speech_bridge',ROOT/'connectors'/'speech'/'bridge'/'server.py')
        speech=importlib.util.module_from_spec(spec);spec.loader.exec_module(speech)
        threading.Thread(target=speech.run_server,args=(17942,),daemon=True).start()
    print('RAVIX Pro listening on 127.0.0.1:'+str(args.port),flush=True)
    ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
