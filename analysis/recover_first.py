"""Append only missing original requests after a documented external interruption."""
import hashlib,json,os,sys,time
from pathlib import Path
from run_study import request,generate,MODEL,DIGEST
from prompts import direct,existence,review
ROOT=Path(__file__).resolve().parents[1]
def main():
 dest=ROOT/'results/first';assert not (dest/'COMPLETE.json').exists();assert not (dest/'STOPPED.json').exists()
 freeze=json.loads((ROOT/'FREEZE.json').read_text())
 assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in freeze['sha256'].items())
 prefix=(ROOT/'results/interruption-01/preserved-prefix.jsonl').read_bytes()
 assert hashlib.sha256(prefix).hexdigest()=='a59637481a55c1cc28632ce84decb8f40bb91f53a0362f34c917c7a058d8d522'
 current=(dest/'calls.jsonl').read_bytes();assert current==prefix,'Recovery starts exactly from the preserved prefix'
 saved=[json.loads(l) for l in current.decode().splitlines()];cohort=json.loads((ROOT/'inputs/cohort.json').read_text());expected=[(c['id'],arm) for c in cohort['cases'] for arm in ['direct','existence','review']]
 assert [(r['case_id'],r['arm']) for r in saved]==expected[:len(saved)]
 tags=request('/api/tags');assert any(m['name']==MODEL and m['digest']==DIGEST for m in tags['models'])
 (dest/'recovery-01-environment.json').write_text(json.dumps({'server_version':request('/api/version'),'tags':tags,'python':sys.version,'preserved_calls':len(saved),'amendment':'RECOVERY_AMENDMENT_01.md','started_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())},indent=2)+'\n')
 lookup={(r['case_id'],r['arm']):r for r in saved};count=len(saved)
 try:
  with (dest/'calls.jsonl').open('a') as f:
   for i,c in enumerate(cohort['cases']):
    for arm in ['direct','existence','review']:
     key=(c['id'],arm)
     if key in lookup:continue
     prompt=direct(c) if arm=='direct' else existence(c) if arm=='existence' else review(c,lookup[(c['id'],'direct')]['response'].get('message',{}).get('content',''))
     result={'case_id':c['id'],'arm':arm,**generate(prompt)}
     f.write(json.dumps(result,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno());lookup[key]=result;count+=1
    if i>=len(saved)//3:print(i+1,'/',len(cohort['cases']),'cases saved;',count,'calls',flush=True)
  assert (dest/'calls.jsonl').read_bytes().startswith(prefix)
  (dest/'COMPLETE.json').write_text(json.dumps({'cases':192,'calls':count,'cohort_sha256':hashlib.sha256((ROOT/'inputs/cohort.json').read_bytes()).hexdigest(),'recovered_interruption':'RECOVERY_AMENDMENT_01.md','original_prefix_calls':66},indent=2)+'\n')
 except Exception as e:
  (dest/'STOPPED.json').write_text(json.dumps({'error':repr(e),'saved_calls':count,'status':'incomplete_no_fallback'},indent=2)+'\n');raise
if __name__=='__main__':main()
