from __future__ import annotations
from typing import Dict,Any,List,Union,Tuple
from .logs import console
from .utils import load_json, save_json
import copy
Expr=Union[List,str,int,float]
class AxiomDB:
 def __init__(self,path:str):
  self.path=path; self.data=load_json(path,default={'version':1,'families':{'arithmetic':[]}})
 def all(self)->List[dict]:
  out=[]; 
  for _,lst in self.data.get('families',{}).items(): out.extend(lst)
  return out
class ProveSolveNeuron:
 name='prove-solve'
 def __init__(self,axioms_path:str):
  self.db=AxiomDB(axioms_path)
 def match(self,pat:Expr,expr:Expr,env=None):
  if env is None: env={}
  if isinstance(pat,str) and pat.isupper(): env[pat]=expr; return True,env
  if type(pat)!=type(expr): return False,env
  if not isinstance(pat,list): return (pat==expr),env
  if not isinstance(expr,list): return False,env
  if len(pat)!=len(expr): return False,env
  ok,env=self.match(pat[0],expr[0],env); 
  if not ok: return False,env
  for p,e in zip(pat[1:],expr[1:]): ok,env=self.match(p,e,env); 
  if not ok: return False,env
  return True,env
 def subst(self,tmpl:Expr,env:dict)->Expr:
  if isinstance(tmpl,str) and tmpl.isupper(): return copy.deepcopy(env[tmpl])
  if isinstance(tmpl,list): return [self.subst(t,env) for t in tmpl]
  return copy.deepcopy(tmpl)
 def rewrite_once(self,expr:Expr):
  for ax in self.db.all():
   pat=ax['pattern']; rew=ax['rewrite']; ok,env=self.match(pat,expr,{})
   if ok: return self.subst(rew,env),True,ax.get('name','axiom')
  if isinstance(expr,list):
   for i,sub in enumerate(expr):
    if isinstance(sub,list): new_sub,changed,name=self.rewrite_once(sub)
    else: new_sub,changed,name=sub,False,''
    if changed:
     out=expr.copy(); out[i]=new_sub; return out,True,name
  return expr,False,''
 def normalize(self,expr:Expr,steps=64):
  trail=[]; cur=expr
  for _ in range(steps):
   nxt,chg,name=self.rewrite_once(cur)
   if not chg: break
   cur=nxt; trail.append(name)
  return cur,trail
 def run(self,ctx:Dict[str,Any]):
  if ctx.get('kind')!='rewrite': console.print('[yellow]Prove/solve: unknown kind, skipping[/]'); return
  expr=ctx['expr']; norm,trail=self.normalize(expr); ctx['proved']=(norm!=expr) or (trail==[]); ctx['proof_trail']=trail; ctx['solution']=norm
  console.print(f"[green]Solved[/]: {expr} → {norm} (steps={len(trail)})")
