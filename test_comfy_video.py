import json
import random
import time
import urllib.parse
import urllib.request
from pathlib import Path

COMFY_URL = "http://127.0.0.1:8188"
WORKFLOW_FILE = Path(r"D:\RamayanaShorts\comfy_workflow_api.json")
OUT_BASE = Path(r"D:\RamayanaShorts\test_output\wan_test_01")

POS_NODE = "6"
NEG_NODE = "7"
SEED_NODE = "3"


def post_json(url: str, payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


workflow = json.loads(WORKFLOW_FILE.read_text(encoding="utf-8"))

workflow[POS_NODE]["inputs"]["text"] = (
    "Ancient Indian royal courtyard at dawn, warm golden sunlight, stone pillars, "
    "subtle camera movement, cinematic atmospheric detail"
)
workflow[NEG_NODE]["inputs"]["text"] = (
    "blurry, static, overexposed, low quality, watermark, text, deformed, extra limbs"
)
workflow[SEED_NODE]["inputs"]["seed"] = random.randint(1, 2**31 - 1)

prompt_id = post_json(f"{COMFY_URL}/prompt", {"prompt": workflow})["prompt_id"]
print("Queued prompt_id:", prompt_id)

history_url = f"{COMFY_URL}/history/{urllib.parse.quote(prompt_id)}"
entry = None
for _ in range(300):  # polls every 2s up to 10 minutes
    hist = get_json(history_url)
    if prompt_id in hist and hist[prompt_id].get("outputs"):
        entry = hist[prompt_id]
        break
    time.sleep(2)

if entry is None:
    raise TimeoutError("Timed out waiting for ComfyUI video output.")

for _nid, out in entry["outputs"].items():
    for bucket in ("videos", "gifs", "images"):
        if out.get(bucket):
            item = out[bucket][0]
            query = urllib.parse.urlencode({
                "filename": item["filename"],
                "subfolder": item.get("subfolder", ""),
                "type": item.get("type", "output"),
            })
            with urllib.request.urlopen(f"{COMFY_URL}/view?{query}", timeout=120) as resp:
                video_bytes = resp.read()
            if len(video_bytes) == 0:
                raise RuntimeError("Downloaded 0-byte file from ComfyUI.")
            OUT_BASE.parent.mkdir(parents=True, exist_ok=True)
            final_path = OUT_BASE.with_suffix(Path(item["filename"]).suffix)
            final_path.write_bytes(video_bytes)
            print("Saved video:", final_path, "| Size:", len(video_bytes), "bytes")
            break
        