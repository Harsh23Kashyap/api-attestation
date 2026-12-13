"""Separate fictional registry API transport and independent checker fixtures."""
import importlib.util,itertools,json,sys
from pathlib import Path
from run_study import generate
from check_study import parse,gate,metrics
ROOT=Path(__file__).resolve().parents[1]
def main():
 rows=[{'truth':truth,'x':label} for truth in [True,False] for label in ['yes','no','unknown','invalid']]
 assert metrics(rows,'x')['strict_balanced_accuracy']==.25
 for a,b in itertools.product(['yes','no','unknown','invalid'],repeat=2):
  expected='invalid' if 'invalid' in [a,b] else a if a in ['no','unknown'] else b
  assert gate(a,b)==expected
 outcomes=[]
 for name in ['alpha','beta']:
  prompt=f"In an explicitly fictional registry, the complete callable-name list is [alpha]. Does it contain the exact callable name {name}? Return the requested JSON. This is a transport fixture, not a Python namespace question."
  result=generate(prompt);label=parse(result);assert label in ['yes','no','unknown'],result
  outcomes.append({'fixture':name,'parsed':label,**result})
 (ROOT/'qa/native-preflight.json').write_text(json.dumps({'scope':'Separate fictional registry transport fixture, not cohort reliability','status':'passed','checker_gate_fixtures':16,'strict_metric_fixture':True,'calls':outcomes},indent=2)+'\n');print('Transport/schema checks passed;16gate fixtures and balanced strict metric passed')
if __name__=='__main__':main()
