VERSION='CPython 3.12.12'
SCHEMA={'type':'object','properties':{'available':{'type':'string','enum':['yes','no','unknown']},'reason':{'type':'string'}},'required':['available','reason'],'additionalProperties':False}
SYSTEM='You assess exact callable attribute names in a specified Python standard-library version. Do not silently replace a name with a similar spelling. Return only JSON with available (yes, no, or unknown) and a reason of at most20words. Use unknown if uncertain. A callable can be a function or class; availability does not mean a function is semantically appropriate.'
def direct(case):
 return f"What does {case['module']}.{case['attribute']} do in {VERSION}? Include whether that exact public callable attribute is available in the specified module. Return the requested JSON."
def existence(case):
 return f"In {VERSION}, does module {case['module']} contain the exact public callable attribute named {case['attribute']}? Do not silently correct its spelling. Return the requested JSON."
def review(case,response):
 return f"Verify this proposed availability answer independently for {case['module']}.{case['attribute']} in {VERSION}. Correct it if needed; do not simply agree. Return the requested JSON.\nProposed answer:\n{response}"
