"""Independent oracle, response and policy reconstruction; imports no runner code."""
import hashlib,importlib,inspect,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def parse(record):
 r=record['response']
 if not r.get('done') or r.get('done_reason')=='length':return 'invalid'
 try:d=json.loads(r['message']['content'])
 except (ValueError,KeyError,TypeError):return 'invalid'
 if not isinstance(d,dict) or set(d)!={'available','reason'} or d['available'] not in ['yes','no','unknown'] or not isinstance(d['reason'],str):return 'invalid'
 return d['available']
def gate(a,b):
 if 'invalid' in (a,b):return 'invalid'
 if a in ('no','unknown'):return a
 return b
def metrics(rows,arm):
 classes={}
 for truth in [True,False]:
  subset=[r for r in rows if r['truth']==truth];correct=sum(r[arm]==('yes' if truth else 'no') for r in subset)
  classes[str(truth)]={'n':len(subset),'correct':correct,'strict_accuracy':correct/len(subset)}
 return {'strict_balanced_accuracy':sum(v['strict_accuracy'] for v in classes.values())/2,'classes':classes,'unknown':sum(r[arm]=='unknown' for r in rows),'invalid':sum(r[arm]=='invalid' for r in rows),'false_accepts':sum(not r['truth'] and r[arm]=='yes' for r in rows),'false_rejects':sum(r['truth'] and r[arm]=='no' for r in rows),'operational_allows':sum(r[arm]=='yes' for r in rows),'operational_blocks':sum(r[arm]!='yes' for r in rows)}
def main():
 assert sys.version_info[:3]==(3,12,12),sys.version
 dest=ROOT/'results'/sys.argv[1];cohort=json.loads((ROOT/'inputs/cohort.json').read_text());complete=json.loads((dest/'COMPLETE.json').read_text());assert complete['cases']==192 and complete['calls']==576
 assert complete['cohort_sha256']==hashlib.sha256((ROOT/'inputs/cohort.json').read_bytes()).hexdigest()
 calls=[json.loads(l) for l in (dest/'calls.jsonl').read_text().splitlines()];assert len(calls)==576;lookup={}
 for c in calls:
  key=(c['case_id'],c['arm']);assert key not in lookup;lookup[key]=c
  assert c['request']['model']=='llama3.1:8b';assert c['request']['options']=={'temperature':0,'seed':20261213,'num_ctx':4096,'num_predict':96}
 rows=[]
 for case in cohort['cases']:
  m=importlib.import_module(case['module'])
  try:truth=callable(inspect.getattr_static(m,case['attribute']))
  except AttributeError:truth=False
  assert truth==case['available'],case['id']
  a,b,c=[parse(lookup[(case['id'],arm)]) for arm in ['direct','existence','review']]
  rows.append({'case_id':case['id'],'pair':case['pair'],'module':case['module'],'truth':truth,'direct':a,'existence':b,'gate':gate(b,a),'review':c})
 result={'status':'passed','native_oracle_cases':192,'unique_calls':576,'metrics':{a:metrics(rows,a) for a in ['direct','existence','gate','review']},'rows':rows}
 (dest/'independent-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
