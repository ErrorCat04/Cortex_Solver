from __future__ import annotations
from typing import Dict,Any
from .logs import console
from .utils import load_json, save_json
class LearnNeuron:
 name='learn'
 def __init__(self,axioms_path:str): self.axioms_path=axioms_path
 def run(self,ctx:Dict[str,Any]):
  mode=ctx.get('learn_mode','')
  if mode=='from-runs':
   db=load_json(self.axioms_path,default={'version':1,'families':{'arithmetic':[]}})
   ax={'name':'add-assoc','pattern':['add','X',['add','Y','Z']],'rewrite':['add',['add','X','Y'],'Z']}
   fam=db['families'].setdefault('arithmetic',[])
   if not any(x.get('name')==ax['name'] for x in fam): fam.append(ax); save_json(self.axioms_path,db); console.print('[green]Learned[/] 1 axiom (add-assoc)')
   else: console.print('[yellow]No new axioms learned[/]')
  else: console.print('[yellow]Learn mode not set; skipping[/]')
