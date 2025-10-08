from __future__ import annotations
import json, os, hashlib
def now_stamp():
 import datetime as dt; return dt.datetime.now().strftime('%Y%m%d-%H%M%S')
def stable_hash(obj):
 s=json.dumps(obj,sort_keys=True,ensure_ascii=False); import hashlib as h; return h.sha256(s.encode('utf-8')).hexdigest()[:12]
def ensure_dir(p:str): os.makedirs(p, exist_ok=True)
def save_json(path:str,obj): open(path,'w',encoding='utf-8').write(json.dumps(obj,ensure_ascii=False,indent=2))
def load_json(path:str,default=None):
 import os, json
 if not os.path.exists(path): return default
 return json.load(open(path,'r',encoding='utf-8'))
