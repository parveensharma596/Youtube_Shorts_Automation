import json
import sys
from pathlib import Path

path = Path(r"D:\RamayanaShorts\comfy_workflow_api.json")
workflow = json.loads(path.read_text(encoding="utf-8"))


def out(msg: str) -> None:
    sys.stdout.buffer.write((msg + "\n").encode("utf-8", errors="replace"))
    sys.stdout.buffer.flush()


for node_id, node in workflow.items():
    class_type = node.get("class_type", "Unknown")
    inputs = node.get("inputs", {})
    out(f"Node {node_id}: {class_type} -> keys: {list(inputs.keys())}")
    if "text" in inputs and isinstance(inputs["text"], str):
        preview = inputs["text"][:80].replace("\n", " ")
        out(f"   current text: {preview}")
    if "seed" in inputs:
        out(f"   current seed: {inputs['seed']}")