from __future__ import annotations
from typing import Dict,Any
from .logs import console
import ast
class CPNeuron:
 name='cp'
 def __init__(self):
  try:
   from ortools.sat.python import cp_model # type: ignore
   self.cp_model=cp_model; self.available=True
  except Exception as e:
   self.cp_model=None; self.available=False; self.error=str(e)
 def _parse_knapsack(self,spec:str):
  parts=spec.split(); params={}
  for p in parts[1:]:
   if '=' in p:
    k,v=p.split('=',1)
    try: params[k]=ast.literal_eval(v)
    except Exception: params[k]=v
  return params
 def run(self,ctx:Dict[str,Any]):
  if not self.available: console.print(f"[yellow]CP-SAT unavailable[/] ({getattr(self,'error','')})"); return
  prob=ctx.get('problem','')
  if not (prob.startswith('cp:') or ctx.get('use_cp')): console.print('[yellow]CP: no cp or flag; skipping[/]'); return
  spec=prob[3:].strip()
  if not spec.startswith('knapsack'): console.print("[yellow]CP: only 'knapsack' demo[/]"); return
  p=self._parse_knapsack(spec); W=p.get('weights',[]); V=p.get('values',[]); C=p.get('capacity',0)
  if len(W)!=len(V): console.print('[red]CP knapsack mismatch[/]'); return
  n=len(W); cp=self.cp_model; m=cp.CpModel(); x=[m.NewBoolVar(f'x{i}') for i in range(n)]
  m.Add(sum(W[i]*x[i] for i in range(n))<=C); m.Maximize(sum(V[i]*x[i] for i in range(n)))
  s=cp.CpSolver(); status=s.Solve(m); take=[i for i in range(n) if s.Value(x[i])==1]
  ctx['cp_status']=str(status); ctx['cp_solution']={'take':take,'value':sum(V[i] for i in take),'weight':sum(W[i] for i in take)}
  console.print(f"[green]CP-SAT[/] take={take} value={ctx['cp_solution']['value']} weight={ctx['cp_solution']['weight']}")
