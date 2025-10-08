from __future__ import annotations
from typing import Dict,Any,List
from .logs import banner, console
from .utils import ensure_dir, save_json, now_stamp
class Neuron: name='base'; 
def __init__(self,**cfg): self.cfg=cfg
def run(self,ctx:Dict[str,Any]): raise NotImplementedError
class Engine:
 def __init__(self,ns:List[Neuron]): self.ns=ns
 def run(self,ctx:Dict[str,Any],runs_dir:str)->Dict[str,Any]:
  stamp=now_stamp(); run_dir=f"{runs_dir}/{stamp}"; ensure_dir(run_dir); ctx['run_dir']=run_dir
  for n in self.ns: banner(f"Neuron: {n.name}"); n.run(ctx); save_json(f"{run_dir}/ctx_{n.name}.json",ctx)
  save_json(f"{run_dir}/final_ctx.json",ctx); console.print(f"[green]Run completed[/] → {run_dir}"); return ctx
