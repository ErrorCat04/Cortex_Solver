from __future__ import annotations
from typing import Dict,Any
from .logs import console
class ProposeNeuron:
 name='propose'
 def __init__(self,top_k:int=3): self.top_k=top_k
 def run(self,ctx:Dict[str,Any]):
  sol=ctx.get('solution'); 
  if sol is None: console.print('[yellow]No solution to propose from[/]'); return
  proposals=[sol]; ctx['proposals']=proposals[:self.top_k]; console.print(f"[cyan]Proposals[/] → {len(ctx['proposals'])} candidate(s)")
