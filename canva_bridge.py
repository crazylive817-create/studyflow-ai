"""Single-user loopback-only Canva integration. Credentials and tokens stay server-side."""
import os, base64, hashlib, secrets, time, json, urllib.request, urllib.error, threading
from urllib.parse import urlencode, quote, urlparse

CLIENT=os.getenv('CANVA_CLIENT_ID','').strip()
SECRET=os.getenv('CANVA_CLIENT_SECRET','').strip()
REDIRECT=os.getenv('CANVA_REDIRECT_URI','http://127.0.0.1:8765/api/canva/callback')
PREVIEW=os.getenv('CANVA_ENABLE_GENERATION','').lower()=='true'
LOCAL=os.getenv('STUDYFLOW_HOST','127.0.0.1')=='127.0.0.1' and REDIRECT==f"http://127.0.0.1:{os.getenv('PORT','8765')}/api/canva/callback"
LOCK=threading.RLock(); PENDING={}; TOKEN={}; JOBS={}
BASE='https://api.canva.com/rest/v1/'

def b64(x): return base64.urlsafe_b64encode(x).decode().rstrip('=')
def configured(): return bool(CLIENT and SECRET and LOCAL)
def status():
 with LOCK:return {'configured':configured(),'connected':bool(TOKEN.get('access_token')) and configured(),'preview':PREVIEW and configured()}
def auth_url():
 if not configured():raise ValueError('Canva connection requires administrator setup on the local PC. Manual upload works without it.')
 state=secrets.token_urlsafe(32); verifier=secrets.token_urlsafe(64)
 with LOCK:
  PENDING.clear(); PENDING[state]=(verifier,time.monotonic()+600)
 return 'https://www.canva.com/api/oauth/authorize?'+urlencode({'client_id':CLIENT,'response_type':'code','scope':'design:content:write','state':state,'redirect_uri':REDIRECT,'code_challenge':b64(hashlib.sha256(verifier.encode()).digest()),'code_challenge_method':'S256'})
def request(path, data=None, headers=None):
 try:
  with urllib.request.urlopen(urllib.request.Request(BASE+path,data=data,headers=headers or {}),timeout=25) as r:return json.load(r)
 except urllib.error.HTTPError as e:
  raise ValueError(f'Canva returned HTTP {e.code}. Check account permissions, connection or AI credits. Manual upload is still available.') from None
 except (urllib.error.URLError,TimeoutError):raise ValueError('Canva could not be reached. Try again or use manual upload.') from None

def exchange(fields):
 auth=base64.b64encode((CLIENT+':'+SECRET).encode()).decode()
 result=request('oauth/token',urlencode(fields).encode(),{'Authorization':'Basic '+auth,'Content-Type':'application/x-www-form-urlencoded'})
 if not result.get('access_token'):raise ValueError('Canva did not return an access token.')
 with LOCK:
  refresh=result.get('refresh_token') or TOKEN.get('refresh_token');TOKEN.clear();TOKEN.update(result);TOKEN['refresh_token']=refresh;TOKEN['expiry']=time.monotonic()+int(result.get('expires_in',3600))-60

def callback(q):
 if not configured():raise ValueError('Canva is not configured.')
 with LOCK:
  entry=PENDING.pop(q.get('state',[''])[0],None)
  if not entry or entry[1]<time.monotonic() or not q.get('code'):raise ValueError('Authorization expired, cancelled or invalid. Start again from StudyFlow.')
  TOKEN.clear();JOBS.clear();exchange({'grant_type':'authorization_code','code':q['code'][0],'code_verifier':entry[0],'redirect_uri':REDIRECT})

def access():
 with LOCK:
  if not configured() or not TOKEN.get('access_token'):raise ValueError('Connect Canva first, or use manual upload.')
  if TOKEN['expiry']<=time.monotonic():
   if not TOKEN.get('refresh_token'):TOKEN.clear();raise ValueError('Canva session expired. Reconnect.')
   exchange({'grant_type':'refresh_token','refresh_token':TOKEN['refresh_token']})
  return TOKEN['access_token']

def disconnect():
 with LOCK:TOKEN.clear();JOBS.clear();PENDING.clear()

def start(data, export, native=False):
 token=access(); headers={'Authorization':'Bearer '+token}
 if native:
  if not PREVIEW:raise ValueError('Canva AI preview is disabled. Use Canva import or manual brief.')
  brief=str(data.get('brief','')).strip()
  if not 1<=len(brief)<=5000:raise ValueError('The Canva brief must be 1–5000 characters.')
  path='generations';headers['Content-Type']='application/json';body=json.dumps({'brief':brief,'design_type':{'type':'preset','name':'presentation'}}).encode()
 else:
  path='imports';headers['Content-Type']='application/octet-stream';headers['Import-Metadata']=json.dumps({'title_base64':base64.b64encode((str(data.get('title') or 'StudyFlow')[:50]).encode()).decode(),'mime_type':'application/vnd.openxmlformats-officedocument.presentationml.presentation'});body=export(data,'pptx')
 job=request(path,body,headers)['job']; jid=job['id']
 with LOCK:JOBS[jid]=path
 return {'id':jid,'status':job['status']}

def poll(jid):
 with LOCK:path=JOBS.get(jid)
 if not path:raise ValueError('Unknown Canva job. Start again.')
 job=request(path+'/'+quote(jid,safe=''),headers={'Authorization':'Bearer '+access()})['job'];state=job['status'];out={'status':state}
 if state=='success':
  result=job.get('result',{}); designs=result.get('designs',[]) if path=='imports' else [result.get('design',{})]; urls=[]
  for d in designs:
   u=d.get('urls',{}).get('edit_url','');p=urlparse(u)
   if p.scheme=='https' and p.hostname in ('www.canva.com','canva.com'):urls.append(u)
  out['urls']=urls
 elif state=='failed':out['error']='Canva could not create the design. Use manual upload or copy the brief.'
 return out
