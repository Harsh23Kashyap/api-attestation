"""Check saved evidence and every browser projection without making model calls."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
for p,h in read('SCIENTIFIC_SEAL.json').items():assert sha(p)==h,p
for p,h in read('FREEZE.json')['sha256'].items():assert sha(p)==h,p
manifest=read('WEBSITE_RELEASE.json')
assert manifest=={str(p.relative_to(R)):sha(p.relative_to(R)) for p in (R/'website').rglob('*') if p.is_file()}
a=read('website/study.json');cohort=read('inputs/cohort.json');repro=read('REPRODUCTION.json')
assert a['summary']==read('results/first/summary.json')
assert a['reproduction']['fresh_summary']==read('results/fresh/summary.json')
assert a['cohort_sha256']==sha('inputs/cohort.json')
assert a['modules']==cohort['modules']
assert a['study_status']=='independently_checked_fresh_reproduced'
rows={r['case_id']:r for r in read('results/first/independent-check.json')['rows']}
calls={(r['case_id'],r['arm']):r for r in map(json.loads,(R/'results/first/calls.jsonl').read_text().splitlines())}
assert len(a['cases'])==192 and len(calls)==576
for c,original in zip(a['cases'],cohort['cases']):
 assert {k:v for k,v in c.items() if k not in ('decisions','model_calls')}=={k:v for k,v in original.items() if k!='source_doc'}
 assert c['decisions']==rows[c['id']]
 assert c['model_calls']=={arm:calls[(c['id'],arm)] for arm in ('direct','existence','review')}
assert repro['raw_text_comparison']['equal']==576 and repro['policy_decision_comparison']['equal']==768
prefix=(R/'results/interruption-01/preserved-prefix.jsonl').read_bytes()
assert (R/'results/first/calls.jsonl').read_bytes().startswith(prefix)
assert hashlib.sha256(prefix).hexdigest()=='a59637481a55c1cc28632ce84decb8f40bb91f53a0362f34c917c7a058d8d522'
print(json.dumps({'passed':True,'sealed_files':len(read('SCIENTIFIC_SEAL.json')),'projected_cases':192,'projected_calls':576,'runtime_files':len(manifest)}))
