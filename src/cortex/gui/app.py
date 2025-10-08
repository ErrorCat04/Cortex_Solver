from __future__ import annotations
import os, io, zipfile
from typing import Dict,Any,List
import streamlit as st
from cortex.engine import Engine
from cortex.neurons_atomize import AtomizeNeuron
from cortex.neurons_complexity import ComplexityNeuron
from cortex.neurons_solve import ProveSolveNeuron
from cortex.neurons_propose import ProposeNeuron
from cortex.neurons_learn import LearnNeuron
HAS_SYMPY=HAS_Z3=HAS_CP=HAS_EG=False
try:
 from cortex.neurons_sympy import SympyNeuron; HAS_SYMPY=True
except Exception: pass
try:
 from cortex.neurons_z3 import Z3Neuron; HAS_Z3=True
except Exception: pass
try:
 from cortex.neurons_cp import CPNeuron; HAS_CP=True
except Exception: pass
try:
 from cortex.neurons_egraph import EGraphNeuron; HAS_EG=True
except Exception: pass
def build_engine_gui(data_dir:str,steps:List[str])->Engine:
 ns=[]
 for name in steps:
  if name=='atomize': ns.append(AtomizeNeuron())
  elif name=='complexity': ns.append(ComplexityNeuron())
  elif name=='prove-solve': ns.append(ProveSolveNeuron(axioms_path=f"{data_dir}/axioms.json"))
  elif name=='propose': ns.append(ProposeNeuron())
  elif name=='learn': ns.append(LearnNeuron(axioms_path=f"{data_dir}/axioms.json"))
  elif name=='sympy' and HAS_SYMPY: ns.append(SympyNeuron())
  elif name=='z3' and HAS_Z3: ns.append(Z3Neuron())
  elif name=='cp' and HAS_CP: ns.append(CPNeuron())
  elif name=='egraph' and HAS_EG: ns.append(EGraphNeuron())
 return Engine(ns)
def run_pipeline(problem:str,use_sympy:bool,use_z3:bool,use_cp:bool,use_egraph:bool,prove:bool,propose:bool,learn_mode:str|None,runs_dir:str='runs')->Dict[str,Any]:
 data_dir=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','data'))
 pipeline=['atomize','complexity']
 if problem.startswith('sympy:') and use_sympy and HAS_SYMPY: pipeline+=['sympy']
 if problem.startswith('smt:') and use_z3 and HAS_Z3: pipeline+=['z3']
 if problem.startswith('cp:') and use_cp and HAS_CP: pipeline+=['cp']
 if problem.startswith('egraph:') and use_egraph and HAS_EG: pipeline+=['egraph']
 if prove or problem: pipeline+=['prove-solve']
 if propose: pipeline+=['propose']
 if learn_mode: pipeline+=['learn']
 engine=build_engine_gui(data_dir,pipeline)
 ctx={'problem':problem,'runs_dir':runs_dir,'use_sympy':use_sympy,'use_z3':use_z3,'use_cp':use_cp,'use_egraph':use_egraph}
 if learn_mode: ctx['learn_mode']=learn_mode
 engine.run(ctx,runs_dir=runs_dir); return ctx
def zip_run_folder(run_dir:str)->bytes:
 bio=io.BytesIO(); base=os.path.dirname(run_dir)
 with zipfile.ZipFile(bio,'w',zipfile.ZIP_DEFLATED) as z:
  for root,_,files in os.walk(run_dir):
   for f in files:
    full=os.path.join(root,f); rel=os.path.relpath(full,base); z.write(full,arcname=rel)
 return bio.getvalue()
def main():
 st.set_page_config(page_title='CORTEX — GUI',layout='wide'); st.title('🧠 CORTEX — Universal Meta-Solver (GUI)')
 st.sidebar.header('Contexte & Plugins')
 mode=st.sidebar.selectbox('Type de problème',['rewrite','sympy','smt','cp','egraph'])
 use_sympy=st.sidebar.checkbox('Activer SymPy',value=HAS_SYMPY)
 use_z3=st.sidebar.checkbox('Activer Z3 (SMT)',value=HAS_Z3)
 use_cp=st.sidebar.checkbox('Activer OR-Tools CP-SAT',value=HAS_CP)
 use_egraph=st.sidebar.checkbox('Activer E-graphs (egglog)',value=HAS_EG)
 st.sidebar.header('Étapes')
 prove=st.sidebar.checkbox('Prove/Solve',value=True)
 propose=st.sidebar.checkbox('Proposer des solutions',value=True)
 learn=st.sidebar.checkbox('Apprendre des axiomes (from-runs)',value=False)
 runs_dir=st.sidebar.text_input('Dossier des runs',value='runs')
 st.subheader('📝 Définition du problème')
 defaults={'rewrite':'rewrite: (mul (add x y) 2)','sympy':'sympy: (x+2)*(x+3)','smt':'smt: x + y == 5; x >= 0; y >= 0','cp':'cp: knapsack weights=[2,3,4] values=[3,4,5] capacity=5','egraph':'egraph: (mul (add x y) 2)'}
 problem=st.text_area('Spécification',value=defaults.get(mode,'rewrite: (mul (add x y) 2)'),height=120)
 learn_mode='from-runs' if learn else None
 if st.button('🚀 Lancer le run'):
  with st.spinner('Exécution…'):
   ctx=run_pipeline(problem.strip(),use_sympy,use_z3,use_cp,use_egraph,prove,propose,learn_mode,runs_dir)
  st.success('Run terminé ✅')
  c=st.columns(3); c[0].metric('Atoms',str(ctx.get('atom_count','—'))); c[1].metric('Complexité',str(ctx.get('complexity','—'))); c[2].metric('Profondeur',str(ctx.get('depth','—')))
  with st.expander('🔎 S-expression / Atomes'): st.write('**Expr**:',ctx.get('expr','—')); st.write('**Atoms**:',ctx.get('atoms',[]))
  with st.expander('🧩 Solution & Preuve'): st.write('**Solution**:',ctx.get('solution','—')); st.write('**Trail de preuve**:',ctx.get('proof_trail',[])); st.write('**Propositions**:',ctx.get('proposals',[]))
  titles=[]; 
  if 'sympy_simplified' in ctx or 'sympy_expr' in ctx: titles.append('SymPy')
  if 'z3_status' in ctx or 'z3_model' in ctx: titles.append('Z3')
  if 'cp_solution' in ctx: titles.append('CP-SAT')
  if 'egraph_output' in ctx: titles.append('E-graphs')
  if titles:
   tabs=st.tabs(titles); idx=0
   if 'SymPy' in titles: 
    with tabs[idx]: st.write('**Expression**:',ctx.get('sympy_expr','—')); st.write('**Simplifiée**:',ctx.get('sympy_simplified','—')); idx+=1
   if 'Z3' in titles: 
    with tabs[idx]: st.write('**Status**:',ctx.get('z3_status','—')); st.write('**Modèle**:',ctx.get('z3_model',{})); idx+=1
   if 'CP-SAT' in titles: 
    with tabs[idx]: st.write('**Solution**:',ctx.get('cp_solution',{})); st.write('**Status**:',ctx.get('cp_status','—')); idx+=1
   if 'E-graphs' in titles: 
    with tabs[idx]: st.code(ctx.get('egraph_output',''),language='text'); idx+=1
  run_dir=ctx.get('run_dir')
  if run_dir and os.path.isdir(run_dir):
   data=zip_run_folder(run_dir)
   st.download_button('📦 Télécharger les artefacts du run (ZIP)',data=data,file_name=os.path.basename(run_dir)+'.zip',mime='application/zip')
if __name__=='__main__': main()
