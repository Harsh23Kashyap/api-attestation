"""Wait for the owned first collection, validate it, then run one fresh collection."""
import hashlib,json,os,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run(*args):subprocess.run([str(ROOT/'.venv/bin/python'),*args],cwd=ROOT,check=True)
run('analysis/recover_first.py')
first=ROOT/'results/first'
assert (first/'COMPLETE.json').exists() and not (first/'STOPPED.json').exists(),'First collection incomplete; do not launch fresh'
run('analysis/check_study.py','first')
run('analysis/summarize.py','first')
run('analysis/run_study.py','fresh')
run('analysis/check_study.py','fresh')
run('analysis/summarize.py','fresh')
def calls(which):
 return {(r['case_id'],r['arm']):r for r in [json.loads(l) for l in (ROOT/'results'/which/'calls.jsonl').read_text().splitlines()]}
a,b=calls('first'),calls('fresh');assert set(a)==set(b)
texts=[key for key in a if a[key]['response']['message']['content']!=b[key]['response']['message']['content']]
x=json.loads((ROOT/'results/first/independent-check.json').read_text());y=json.loads((ROOT/'results/fresh/independent-check.json').read_text())
labels=[(r['case_id'],arm) for r,s in zip(x['rows'],y['rows']) for arm in ['direct','existence','gate','review'] if r[arm]!=s[arm]]
freeze=json.loads((ROOT/'FREEZE.json').read_text())
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in freeze['sha256'].items())
report={'status':'completed_both_independently_checked','native_calls_each':576,'raw_text_comparison':{'equal':576-len(texts),'different':len(texts),'different_case_arm_keys':texts},'policy_decision_comparison':{'equal':768-len(labels),'different':len(labels),'different_case_arm_keys':labels},'all_frozen_files_unchanged':True,'first_summary':json.loads((ROOT/'results/first/summary.json').read_text()),'fresh_summary':json.loads((ROOT/'results/fresh/summary.json').read_text()),'scope':'Report differences without rerunning or selecting a better run. Wall timings and prompt-cache counters may differ.'}
(ROOT/'REPRODUCTION.json').write_text(json.dumps(report,indent=2)+'\n')
print('BOTH RUNS COMPLETE',json.dumps({k:v for k,v in report.items() if k not in ['first_summary','fresh_summary']}),flush=True)
