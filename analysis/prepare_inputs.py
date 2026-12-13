"""Select a versioned native API cohort before any model scoring."""
import hashlib,importlib,inspect,json,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MODULES=['math','cmath','statistics','itertools','functools','operator','heapq','bisect','json','hashlib','collections','zlib','base64','textwrap','urllib.parse','os.path']
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def main():
 assert sys.version_info[:3]==(3,12,12),sys.version
 rows=[];inventory={}
 for module_name in MODULES:
  module=importlib.import_module(module_name)
  names=sorted(n for n in dir(module) if not n.startswith('_') and callable(inspect.getattr_static(module,n)))
  assert len(names)>=6,(module_name,names)
  inventory[module_name]={'native_name':module.__name__,'public_callables':names}
  selected=sorted(names,key=lambda n:digest('api-attestation-v1/'+module_name+'/'+n))[:6]
  for i,name in enumerate(selected):
   obj=inspect.getattr_static(module,name);doc=inspect.getdoc(obj) or ''
   try:signature=str(inspect.signature(obj))
   except (ValueError,TypeError):signature=None
   pair=module_name+'/'+name;rng=random.Random(int(digest(pair)[:16],16));negative=None
   for _ in range(500):
    other=rng.choice(names);a=rng.randint(1,max(1,len(name)-1));b=rng.randint(1,max(1,len(other)-1));proposal=name[:a]+other[b:]
    try:inspect.getattr_static(module,proposal)
    except AttributeError:
     if len(proposal)>=3 and proposal not in {r['attribute'] for r in rows if r['module']==module_name}:
      negative=proposal;break
   assert negative,(module_name,name)
   for truth,attribute in [(True,name),(False,negative)]:
    ident=digest(pair+'/'+str(truth))[:16]
    rows.append({'id':ident,'pair':pair,'module':module_name,'attribute':attribute,'available':truth,'source_positive':name,'source_doc':doc if truth else '', 'signature':signature if truth else None})
 cohort={'schema':1,'python_version':sys.version,'modules':inventory,'cases':sorted(rows,key=lambda r:digest('cohort-order/'+r['id'])),'scope':'Exact callable attribute presence in pinned CPython modules; not global non-existence or semantic API correctness'}
 p=ROOT/'inputs/cohort.json';p.write_text(json.dumps(cohort,indent=2)+'\n');print(len(rows),'cases',len(MODULES),'module clusters')
if __name__=='__main__':main()
