from __future__ import annotations
from typing import Dict,Any
from .logs import console
class SympyNeuron:
 name='sympy'
 def __init__(self):
  try:
   import sympy as sp # type: ignore
   self.sp=sp; self.available=True
  except Exception as e:
   self.sp=None; self.available=False; self.error=str(e)
 def run(self,ctx:Dict[str,Any]):
  if not self.available: console.print(f"[yellow]SymPy unavailable[/] ({getattr(self,'error','')})"); return
  prob=ctx.get('problem','')
  if not (prob.startswith('sympy:') or ctx.get('use_sympy') or ctx.get('kind')=='rewrite'): console.print('[yellow]SymPy: nothing to do[/]'); return
  sp=self.sp
  if prob.startswith('sympy:'):
   expr=sp.sympify(prob[6:].strip())
  elif ctx.get('kind')=='rewrite':
   def conv(e):
    if isinstance(e,list):
     op=e[0]
     if op=='add': 
      r=None
      for x in e[1:]:
       r = (conv(x) if r is None else r + conv(x))
      return r
     if op=='mul':
      r=None
      for x in e[1:]:
       r = (conv(x) if r is None else r * conv(x))
      return r
     return sp.Symbol(str(op))
    else:
     try: return sp.Integer(e)
     except Exception:
      try: return sp.Float(e)
      except Exception: return sp.Symbol(str(e))
   expr=conv(ctx.get('expr'))
  else: return
  simp=sp.simplify(expr); ctx['sympy_expr']=str(expr); ctx['sympy_simplified']=str(simp); console.print(f"[cyan]SymPy simplify[/] {expr} → {simp}")
