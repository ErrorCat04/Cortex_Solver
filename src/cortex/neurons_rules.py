from __future__ import annotations
from typing import Dict,Any
from .logs import console
from .utils import save_json
import os,re
class RulesNeuron:
 name='rules'
 def __init__(self,out_dir_key:str='run_dir'): self.out_dir_key=out_dir_key; self.rules={'ops':{}}
 def parse(self,src:str):
  lines=[l.strip() for l in src.splitlines() if l.strip() and not l.strip().startswith('#')]
  for ln in lines:
   if ln.upper().startswith('DEFINE'):
    m=re.match(r'DEFINE\s+(\S+)\s+WITH\s+(.+)$',ln,re.I)
    if m: op,law=m.groups(); self.rules['ops'].setdefault(op,{'laws':{},'bindings':{}}); self.rules['ops'][op]['laws']['default']=law
   elif ln.upper().startswith('REPLACE'):
    m=re.match(r'REPLACE\s+(\S+)\s+WITH\s+(.+)$',ln,re.I)
    if m: op,law=m.groups(); self.rules['ops'].setdefault(op,{'laws':{},'bindings':{}}); self.rules['ops'][op]['laws']['default']=law
   elif ln.upper().startswith('BIND'):
    m=re.match(r'BIND\s+(\S+)\s+TO\s+(\S+)\s+FOR\s*([+-])$',ln,re.I)
    if m: op,law,sig=m.groups(); self.rules['ops'].setdefault(op,{'laws':{},'bindings':{}}); self.rules['ops'][op]['bindings'][sig]=law
 def run(self,ctx:Dict[str,Any]):
  src=ctx.get('rules') or ''
  rf=ctx.get('rules_file')
  if rf and os.path.exists(rf): src=open(rf,'r',encoding='utf-8').read()
  if not src: console.print('[yellow]Rules: no DSL provided; skipping[/]'); return
  self.parse(src); out=os.path.join(ctx.get(self.out_dir_key,'.'),'rules_active.json'); save_json(out,self.rules); ctx['rules_active']=self.rules; console.print(f"[green]Rules parsed[/] → {out}")
