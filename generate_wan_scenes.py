import json
import random
import time
import urllib.parse
import urllib.request
from pathlib import Path

COMFY_URL = "http://127.0.0.1:8188"
WORKFLOW_FILE = Path(r"D:\RamayanaShorts\comfy_workflow_api.json")
SCENES_DIR = Path(r"D:\RamayanaShorts\temp_scenes\day_001")

POS_NODE = "6"
NEG_NODE = "7"
SEED_NODE = "3"
LATENT_NODE = "40"

SCENE_PROMPTS = [
    (
        "Cinematic vertical scene of an ancient Indian royal palace courtyard at dusk, "
        "warm flickering oil lamps, carved stone pillars, solemn regal atmosphere, "
        "slow camera push in, high detail, dramatic lighting"
    ),
    (
        "Dramatic vertical scene of an ancient twilight battlefield near a stone fortress, "
        "drifting smoke, glowing embers, warm orange and deep shadow contrast, "
        "slow cinematic pan, high detail"
    ),
    (
        "Somber vertical scene inside an ancient Indian palace hall at night, "
        "dim glowing diyas, heavy shadows, gentle drifting incense smoke, "
        "slow camera drift, emotional tragic mood, high detail"
    ),
]

NEGATIVE_PROMPT = (
    "blurry, static, low quality, text, subtitles, watermark, deformed, extra limbs, "
    "overexposed, modern objects"
)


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


def render_wan_scene(prompt_text: str, out_base: Path, width: int = 480, height: int = 832, length: int = 33) -> Path:
    workflow = json.loads(WORKFLOW_FILE.read_text(encoding="utf-8"))
    workflow[POS_NODE]["inputs"]["text"] = prompt_text
    workflow[NEG_NODE]["inputs"]["text"] = NEGATIVE_PROMPT
    workflow[SEED_NODE]["inputs"]["seed"] = random.randint(1, 2**31 - 1)

    if LATENT_NODE in workflow:
        latent_in = workflow[LATENT_NODE]["inputs"]
        if "width" in latent_in:
            latent_in["width"] = width
        if "height" in latent_in:
            latent_in["height"] = height
        if "length" in latent_in:
            latent_in["length"] = length

    prompt_id = post_json(f"{COMFY_URL}/prompt", {"prompt": workflow})["prompt_id"]
    print(f"Queued {out_base.name} -> prompt_id: {prompt_id}")

    history_url = f"{COMFY_URL}/history/{urllib.parse.quote(prompt_id)}"
    entry = None
    for _ in range(300):
        hist = get_json(history_url)
        if prompt_id in hist and hist[prompt_id].get("outputs"):
            entry = hist[prompt_id]
            break
        time.sleep(2)

    if entry is None:
        raise TimeoutError(f"Timed out waiting for {out_base.name}")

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
                    data = resp.read()
                if len(data) == 0:
                    raise RuntimeError(f"0-byte file returned for {out_base.name}")
                out_base.parent.mkdir(parents=True, exist_ok=True)
                target = out_base.with_suffix(Path(item["filename"]).suffix)
                target.write_bytes(data)
                print(f"Saved {target} ({len(data)} bytes)")
                return target

    raise RuntimeError(f"No output found in history for {out_base.name}")


if __name__ == "__main__":
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    generated = []
    for idx, scene_prompt in enumerate(SCENE_PROMPTS, start=1):
        clip = render_wan_scene(scene_prompt, SCENES_DIR / f"scene_{idx:02d}")
        generated.append(clip)
    print("Generated scenes:", [str(p) for p in generated])