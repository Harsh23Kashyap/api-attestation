import json,random,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 dest=ROOT/'results'/sys.argv[1];check=json.loads((dest/'independent-check.json').read_text());rows=check['rows'];modules=sorted({r['module'] for r in rows});groups={m:[r for r in rows if r['module']==m] for m in modules}
 def correct(r,arm):return int(r[arm]==('yes' if r['truth'] else 'no'))
 def delta(r):return correct(r,'gate')-correct(r,'review')
 rng=random.Random(20261213);boot=[]
 for _ in range(10000):
  sample=[r for m in rng.choices(modules,k=len(modules)) for r in groups[m]];boot.append(100*statistics.mean(delta(r) for r in sample))
 boot.sort();calls=[json.loads(l) for l in (dest/'calls.jsonl').read_text().splitlines()]
 tokens={a:{'prompt_eval_count':sum(c['response'].get('prompt_eval_count',0) for c in calls if c['arm']==a),'eval_count':sum(c['response'].get('eval_count',0) for c in calls if c['arm']==a)} for a in ['direct','existence','review']}
 out={'cases':192,'module_clusters':16,'unique_native_calls':576,'primary_gate_minus_review_pp':100*statistics.mean(delta(r) for r in rows),'descriptive_module_bootstrap_95pct':[boot[249],boot[9749]],'paired_gains':sum(delta(r)>0 for r in rows),'paired_losses':sum(delta(r)<0 for r in rows),'paired_ties':sum(delta(r)==0 for r in rows),'metrics':check['metrics'],'physical_token_counts_by_stage':tokens,'logical_calls_per_case':{'direct':1,'gate':2,'review':2,'native_lookup':0},'scope':'Declared exact callable availability only; not generated reason factuality or whole PhantomBench reproduction'}
 (dest/'summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
