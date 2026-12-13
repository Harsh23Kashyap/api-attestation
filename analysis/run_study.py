import hashlib,json,os,sys,time,urllib.request
from pathlib import Path
from prompts import SYSTEM,SCHEMA,direct,existence,review
ROOT=Path(__file__).resolve().parents[1]
MODEL='llama3.1:8b'
DIGEST='46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e'
def request(path,payload=None):
 data=None if payload is None else json.dumps(payload).encode()
 with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:11434'+path,data=data,headers={'Content-Type':'application/json'}),timeout=240) as r:return json.load(r)
def generate(prompt):
 payload={'model':MODEL,'stream':False,'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':prompt}],'format':SCHEMA,'options':{'temperature':0,'seed':20261213,'num_ctx':4096,'num_predict':96},'keep_alive':'5m'}
 started=time.time();response=request('/api/chat',payload);return {'request':payload,'response':response,'wall_seconds':time.time()-started}
def main():
 dest=ROOT/'results'/sys.argv[1];dest.mkdir(parents=True,exist_ok=False)
 freeze=json.loads((ROOT/'FREEZE.json').read_text())
 for path,digest in freeze['sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
 tags=request('/api/tags');assert any(m['name']==MODEL and m['digest']==DIGEST for m in tags['models'])
 (dest/'environment.json').write_text(json.dumps({'tags':tags,'server_version':request('/api/version'),'python':sys.version,'started_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())},indent=2)+'\n')
 cohort=json.loads((ROOT/'inputs/cohort.json').read_text());calls=0
 try:
  with (dest/'calls.jsonl').open('x') as f:
   for i,c in enumerate(cohort['cases']):
    first=generate(direct(c))
    content=first['response'].get('message',{}).get('content','')
    for arm in ['direct','existence','review']:
     result=first if arm=='direct' else generate(existence(c) if arm=='existence' else review(c,content))
     f.write(json.dumps({'case_id':c['id'],'arm':arm,**result},separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno());calls+=1
    print(i+1,'/',len(cohort['cases']),'cases saved;',calls,'calls',flush=True)
  (dest/'COMPLETE.json').write_text(json.dumps({'cases':len(cohort['cases']),'calls':calls,'cohort_sha256':hashlib.sha256((ROOT/'inputs/cohort.json').read_bytes()).hexdigest()},indent=2)+'\n')
 except Exception as e:
  (dest/'STOPPED.json').write_text(json.dumps({'error':repr(e),'saved_calls':calls,'status':'incomplete_no_fallback'},indent=2)+'\n');raise
if __name__=='__main__':main()
