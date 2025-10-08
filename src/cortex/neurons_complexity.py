from __future__ import annotations
from typing import Dict,Any
from collections import Counter
from math import log2
from .logs import console
class ComplexityNeuron:
 name='complexity'
 def run(self,ctx:Dict[str,Any]):
  atoms=ctx.get('atoms',[])
  if not atoms: ctx['complexity']=0.0; console.print('[yellow]No atoms — complexity=0[/]'); return
  depth=self._depth(ctx.get('expr')); H=self._entropy(atoms); score=0.4*len(atoms)+0.4*H+0.2*depth
  ctx['complexity']=round(score,4); ctx['depth']=depth; ctx['entropy']=round(H,4)
  console.print(f"[magenta]Context complexity[/] → score={ctx['complexity']} depth={depth} H={ctx['entropy']}")
 def _depth(self,e)->int:
  if not isinstance(e,list): return 1
  return 1+max([self._depth(x) for x in e[1:]]+[0])
 def _entropy(self,atoms)->float:
  c=Counter(atoms); n=sum(c.values()); return -sum((v/n)*log2(v/n) for v in c.values())
