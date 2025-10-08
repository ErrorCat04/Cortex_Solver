from __future__ import annotations
from typing import Dict,Any,List,Tuple,Union
from .logs import console
Expr=Union[Tuple,List,str,int,float]
class AtomizeNeuron:
 name='atomize'
 def parse_s_expr(self,s:str)->Expr:
  import re
  toks=re.findall(r'\(|\)|[^\s()]+',s); pos=0
  def atom(t):
   try:
    if '.' in t: return float(t)
    return int(t)
   except: return t
  def parse():
   nonlocal pos
   if pos>=len(toks): return []
   t=toks[pos]; pos+=1
   if t=='(':
    lst=[]; 
    while pos<len(toks) and toks[pos]!=')': lst.append(parse())
    if pos<len(toks) and toks[pos]==')': pos+=1
    return lst
   elif t==')': return []
   else: return atom(t)
  return parse()
 def atoms(self,expr:Expr)->List[str]:
  out=[]
  def visit(e):
   if isinstance(e,list):
    out.append(str(e[0]) if e else 'nil')
    for x in e[1:]: visit(x)
   else: out.append(str(e))
  visit(expr); return out
 def run(self,ctx:Dict[str,Any]):
  prob=ctx.get('problem',''); kind,spec=(prob.split(':',1)+[''])[:2] if ':' in prob else ('raw',prob)
  ctx['kind']=kind
  if kind=='rewrite':
   expr=self.parse_s_expr(spec); ctx['expr']=expr; ctx['atoms']=self.atoms(expr); ctx['atom_count']=len(ctx['atoms']); console.print(f"[cyan]Atomized[/]: {ctx['atom_count']} atoms")
  else:
   ctx['expr']=spec; ctx['atoms']=[]; ctx['atom_count']=0; console.print(f"[yellow]Unknown kind[/]: {kind}")
