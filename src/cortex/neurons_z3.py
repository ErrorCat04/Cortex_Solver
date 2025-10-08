from __future__ import annotations
from typing import Dict,Any
from .logs import console
class Z3Neuron:
 name='z3'
 def __init__(self):
  try:
   import z3 # type: ignore
   self.z3=z3; self.available=True
  except Exception as e:
   self.z3=None; self.available=False; self.error=str(e)
 def _parse(self,raw:str):
  z3=self.z3; syms={}
  import re
  toks=set(re.findall(r"[a-zA-Z_]\w*",raw))
  for t in list(toks):
   if t in {'and','or','not','if','else','for','while','True','False'}: toks.discard(t)
  for t in toks: syms[t]=z3.Int(t)
  env={**syms,'__builtins__':{}}
  env.update({'And':z3.And,'Or':z3.Or,'Not':z3.Not,'If':z3.If,'Abs':z3.Abs})
  clauses=[]
  for part in raw.split(';'):
   e=part.strip()
   if not e: continue
   node=eval(e,env,{}); clauses.append(node)
  return syms,clauses
 def run(self,ctx:Dict[str,Any]):
  if not self.available: console.print(f"[yellow]Z3 unavailable[/] ({getattr(self,'error','')})"); return
  prob=ctx.get('problem','')
  if not (prob.startswith('smt:') or ctx.get('use_z3')): console.print('[yellow]Z3: no smt or flag; skipping[/]'); return
  raw=prob[4:].strip() if prob.startswith('smt:') else ctx.get('constraints','')
  z3=self.z3; syms,cls=self._parse(raw); s=z3.Solver(); [s.add(c) for c in cls]
  res=s.check(); ctx['z3_status']=str(res)
  if res==z3.sat:
   m=s.model(); sol={str(d):(m[d].as_long() if m[d].is_int_value() else str(m[d])) for d in m.decls()}
   ctx['z3_model']=sol; console.print(f"[green]Z3 SAT[/] model={sol}")
  elif res==z3.unsat: console.print('[red]Z3 UNSAT[/]')
  else: console.print('[yellow]Z3 UNKNOWN[/]')
