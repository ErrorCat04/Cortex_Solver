from __future__ import annotations
from typing import Dict,Any
from .logs import console
import shutil, subprocess, tempfile, os
class EGraphNeuron:
 name='egraph'
 def __init__(self): self.egglog=shutil.which('egglog'); self.available=self.egglog is not None
 def run(self,ctx:Dict[str,Any]):
  prob=ctx.get('problem','')
  if not (prob.startswith('egraph:') or ctx.get('use_egraph')): console.print('[yellow]EGraph: no egraph or flag[/]'); return
  if not self.available: console.print('[yellow]EGraph: egglog CLI not found[/]'); return
  spec=prob[7:].strip(); prog='; egglog demo\n(run)\n'
  with tempfile.TemporaryDirectory() as td:
   p=os.path.join(td,'prog.egg'); open(p,'w',encoding='utf-8').write(prog)
   try:
    out=subprocess.check_output([self.egglog,p],stderr=subprocess.STDOUT,text=True,timeout=10); ctx['egraph_output']=out; console.print('[green]EGraph ran[/] (demo)')
   except Exception as e: console.print(f"[red]EGraph error[/] {e}")
