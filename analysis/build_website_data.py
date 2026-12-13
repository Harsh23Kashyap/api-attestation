import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 cohort=json.loads((ROOT/'inputs/cohort.json').read_text());out={'schema':1,'python_version':'CPython3.12.12','cohort_sha256':hashlib.sha256((ROOT/'inputs/cohort.json').read_bytes()).hexdigest(),'modules':cohort['modules'],'cases':[{k:v for k,v in r.items() if k!='source_doc'} for r in cohort['cases']],'study_status':'collecting_no_finding_claimed'}
 result=ROOT/'results/first/summary.json'
 if result.exists():
  assert (ROOT/'REPRODUCTION.json').exists(),'Do not project a final result before fresh validation'
  out['summary']=json.loads(result.read_text());out['study_status']='independently_checked_fresh_reproduced'
  reproduction=json.loads((ROOT/'REPRODUCTION.json').read_text());out['reproduction']={k:reproduction[k] for k in ['status','raw_text_comparison','policy_decision_comparison','all_frozen_files_unchanged','fresh_summary','scope']};out['first_collection_recovery']='66 original calls preserved; missing requests appended under RECOVERY_AMENDMENT_01.md'
  calls=[json.loads(l) for l in (ROOT/'results/first/calls.jsonl').read_text().splitlines()];lookup={(r['case_id'],r['arm']):r for r in calls};decisions={r['case_id']:r for r in json.loads((ROOT/'results/first/independent-check.json').read_text())['rows']}
  for c in out['cases']:
   c['decisions']=decisions[c['id']];c['model_calls']={arm:lookup[(c['id'],arm)] for arm in ['direct','existence','review']}
 (ROOT/'website/study.json').write_text(json.dumps(out,separators=(',',':'))+'\n');print(out['study_status'],len(out['cases']),'cases')
if __name__=='__main__':main()
