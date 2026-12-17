"""Start the independent Pro backend on demand; never start the old app."""
import json,os,subprocess,time,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def online():
 try:
  with urllib.request.urlopen('http://127.0.0.1:17941/status',timeout=1) as r:
   status=json.load(r)
   return status.get('product')=='RAVIX Pro' and Path(status.get('install_root','')).resolve()==ROOT.resolve() and status.get('hubVersion')=='0.2.14'
 except Exception:return False
def ensure():
 if online():return
 state=Path(os.environ.get('RAVIX_PRO_STATE',str(Path(os.environ.get('LOCALAPPDATA',str(ROOT)))/'RAVIX Pro')));state.mkdir(parents=True,exist_ok=True)
 env=os.environ.copy();env['RAVIX_PRO_STATE']=str(state);env['SPEECH_BRIDGE_DATA']=str(state/'speech');env['PATH']=str(ROOT/'runtime')+os.pathsep+env.get('PATH','')
 with (state/'backend.log').open('ab') as log:
  subprocess.Popen([str(ROOT/'runtime'/'python.exe'),str(ROOT/'app'/'hub.py')],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),close_fds=True)
 for _ in range(60):
  if online():return
  time.sleep(.15)
 raise RuntimeError('Pro hub did not start. Check '+str(state/'backend.log'))
if __name__=='__main__':ensure()
