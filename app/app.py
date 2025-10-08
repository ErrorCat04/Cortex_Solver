
# CORTEX_V3_FUSION/app.py
from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import uvicorn
import gradio as gr

# Import the core pipeline/tools from the Pro GUI library we copied into src/cortex
# We keep imports defensive in case some optional deps are missing.
try:
    from cortex.core.pipeline import run_pipeline  # hypothetical function name
except Exception:
    run_pipeline = None

try:
    from cortex import __version__ as cortex_version
except Exception:
    cortex_version = "unknown"

app = FastAPI(title="CORTEX V3 — FUSION", version="1.0.0")
router = APIRouter(prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SolveRequest(BaseModel):
    problem: str = Field(..., description="Problem/spec string")
    use_sympy: bool = Field(False, description="Use SymPy helpers if available")
    use_z3: bool = Field(False, description="Use Z3 solver if available")
    max_steps: int = Field(256, ge=1, le=100000)
    depth: int = Field(4, ge=0, le=128)

@router.post("/solve")
def solve(req: SolveRequest) -> Dict[str, Any]:
    """
    Unifies the backends: expose a single /api/solve endpoint.
    Prefer using the Pro GUI 'run_pipeline' if available; otherwise echo.
    """
    if run_pipeline is None:
        return {
            "ok": False,
            "note": "run_pipeline() not found; please ensure Pro GUI core is present",
            "echo": req.model_dump(),
        }
    try:
        result = run_pipeline(
            problem=req.problem,
            use_sympy=req.use_sympy,
            use_z3=req.use_z3,
            max_steps=req.max_steps,
            depth=req.depth,
        )
        return {"ok": True, "engine":"pro_gui", "version": cortex_version, "result": result}
    except Exception as e:
        return {"ok": False, "engine":"pro_gui", "error": str(e)}

@router.get("/health")
def health() -> Dict[str, Any]:
    return {"ok": True, "cortex_version": cortex_version}

app.include_router(router)

# ---- Gradio UI mounted at /ui ----
def build_ui():
    with gr.Blocks(title="CORTEX V3 — FUSION") as demo:
        gr.Markdown("# CORTEX V3 — FUSION\nUnified API + UI (/ui)")
        with gr.Row():
            problem = gr.Textbox(label="Problem / Spec", placeholder="e.g. hilbert16 0,0 -> 1", lines=3)
        with gr.Row():
            use_sympy = gr.Checkbox(label="Use SymPy", value=False)
            use_z3 = gr.Checkbox(label="Use Z3", value=False)
        with gr.Row():
            max_steps = gr.Slider(1, 10000, value=256, step=1, label="Max steps")
            depth = gr.Slider(0, 64, value=4, step=1, label="Depth")
        out = gr.JSON(label="Result")

        def _local_call(p, s, z, ms, d):
            # Call the local python function directly for zero-HTTP latency
            if run_pipeline is None:
                return {"ok": False, "note": "run_pipeline() missing in core."}
            try:
                r = run_pipeline(problem=p, use_sympy=s, use_z3=z, max_steps=int(ms), depth=int(d))
                return {"ok": True, "result": r}
            except Exception as e:
                return {"ok": False, "error": str(e)}

        btn = gr.Button("Solve")
        btn.click(_local_call, [problem, use_sympy, use_z3, max_steps, depth], out)
    return demo

gradio_app = build_ui()
app = gr.mount_gradio_app(app, gradio_app, path="/ui")

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
