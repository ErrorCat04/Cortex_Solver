from rich.console import Console
from rich.table import Table
from rich import box
console=Console()
def banner(title,subtitle=''): console.rule(f"[bold cyan]{title}[/] {subtitle}")
def kv_table(d,title='Meta'):
 t=Table(title=title,box=box.SIMPLE,show_lines=False); t.add_column('Key',style='bold cyan'); t.add_column('Value')
 for k,v in d.items(): t.add_row(str(k),str(v)); console.print(t)
def run_header(run_dir,meta): banner('CORTEX — Universal Meta‑Solver','[green]Run started[/]'); kv_table({'run_dir':run_dir,**meta},title='Run')
