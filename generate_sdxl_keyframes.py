import json
import random
import time
import urllib.parse
import urllib.request
from pathlib import Path

COMFY_URL = "http://127.0.0.1:8188"
SDXL_WORKFLOW_FILE = Path(r"D:\RamayanaShorts\sdxl_keyframe_api.json")
KEYFRAMES_DIR = Path(r"D:\RamayanaShorts\temp_scenes\day_001\keyframes")

CHECKPOINT_NAME = "Juggernaut-XL_v9_RunDiffusionPhoto_v2.safetensors"
WIDTH = 768
HEIGHT = 1344

KEYFRAME_PROMPTS = {
    "kf_01_sulochana_palace": (
        "Vertical medium portrait of Sulochana, a noble ancient Indian royal bride of Lanka "
        "in an ornate crimson and gold Banarasi silk saree with intricate zari border, traditional "
        "Indian gold temple jewelry, nath nose ring, and delicate sindoor, standing in a grand "
        "ancient Indian royal palace courtyard with carved sandstone pillars and glowing brass oil "
        "lamps at dusk, solemn sorrowful expression, dramatic cinematic lighting, photorealistic"
    ),
    "kf_02_meghnad_valor": (
        "Vertical medium shot of Meghnad, a fierce ancient Indian royal warrior son of Ravana "
        "wearing ornate ancient Indian bronze and gold kshatriya armor, shoulder guards, armlets, "
        "and a regal carved Indian crown on a dramatic twilight battlefield overlooking ancient "
        "stone ramparts, drifting ash and glowing embers, noble heroic expression, cinematic lighting"
    ),
    "kf_03_mandodari_grief": (
        "Vertical medium shot of Mandodari, a regal ancient Indian empress in rich dark maroon "
        "and gold silk attire with heavy traditional gold necklaces and crown ornament, standing "
        "beside a sorrowful royal woman in a grand ancient Indian palace hall at night, heads "
        "bowed in deep grief and mourning with flickering brass diyas and incense smoke, dramatic shadows"
    ),
}

NEGATIVE_PROMPT = (
    "blurry, deformed hands, extra fingers, bad anatomy, disfigured face, text, watermark, "
    "modern clothing, cartoon, anime, plastic skin, overexposed"
)


def post_json(url: str, payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"ComfyUI HTTP {e.code}: {err_body}") from e


def resolve_checkpoint_name() -> str:
    info = get_json(f"{COMFY_URL}/object_info/CheckpointLoaderSimple")
    available = info["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
    for item in available:
        if "juggernaut" in item.lower():
            return item
    raise RuntimeError(f"Juggernaut checkpoint not found in ComfyUI! Available: {available}")
    


def get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def configure_workflow(workflow: dict, prompt_text: str) -> None:
    sampler_id = None
    for nid, node in workflow.items():
        ctype = node.get("class_type", "")
        inputs = node.get("inputs", {})

        if "ckpt_name" in inputs:
            inputs["ckpt_name"] = resolve_checkpoint_name()

        if ctype == "EmptyLatentImage" or ("width" in inputs and "height" in inputs and "batch_size" in inputs):
            inputs["width"] = WIDTH
            inputs["height"] = HEIGHT

        if "KSampler" in ctype:
            sampler_id = nid
            if "seed" in inputs:
                inputs["seed"] = random.randint(1, 2**31 - 1)
            if "noise_seed" in inputs:
                inputs["noise_seed"] = random.randint(1, 2**31 - 1)
            if "steps" in inputs:
                inputs["steps"] = 28
            if "cfg" in inputs:
                inputs["cfg"] = 5.5
            if "sampler_name" in inputs:
                inputs["sampler_name"] = "dpmpp_2m"
            if "scheduler" in inputs:
                inputs["scheduler"] = "karras"

    if sampler_id is None:
        raise RuntimeError(f"No KSampler node found in {SDXL_WORKFLOW_FILE}. Available nodes: {list(workflow.keys())}")

    sampler_inputs = workflow[sampler_id]["inputs"]
    pos_link = sampler_inputs.get("positive")
    neg_link = sampler_inputs.get("negative")

    if isinstance(pos_link, list) and str(pos_link[0]) in workflow:
        pos_id = str(pos_link[0])
        workflow[pos_id]["inputs"]["text"] = prompt_text
    else:
        raise RuntimeError(f"Could not trace positive prompt node from KSampler {sampler_id}: {pos_link}")

    if isinstance(neg_link, list) and str(neg_link[0]) in workflow:
        neg_id = str(neg_link[0])
        if "text" in workflow[neg_id]["inputs"]:
            workflow[neg_id]["inputs"]["text"] = NEGATIVE_PROMPT


def generate_keyframe(name: str, prompt_text: str, out_base: Path) -> Path:
    workflow = json.loads(SDXL_WORKFLOW_FILE.read_text(encoding="utf-8"))
    configure_workflow(workflow, prompt_text)

    prompt_id = post_json(f"{COMFY_URL}/prompt", {"prompt": workflow})["prompt_id"]
    print(f"[{name}] Queued prompt_id: {prompt_id}")

    history_url = f"{COMFY_URL}/history/{urllib.parse.quote(prompt_id)}"
    entry = None
    for _ in range(240):
        hist = get_json(history_url)
        if prompt_id in hist:
            status = hist[prompt_id].get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI error for {name}: {status}")
            if hist[prompt_id].get("outputs"):
                entry = hist[prompt_id]
                break
        time.sleep(2)

    if entry is None:
        raise TimeoutError(f"Timed out waiting for keyframe {name}")

    for _nid, out in entry["outputs"].items():
        if out.get("images"):
            item = out["images"][0]
            query = urllib.parse.urlencode({
                "filename": item["filename"],
                "subfolder": item.get("subfolder", ""),
                "type": item.get("type", "output"),
            })
            with urllib.request.urlopen(f"{COMFY_URL}/view?{query}", timeout=60) as resp:
                img_bytes = resp.read()
            if len(img_bytes) == 0:
                raise RuntimeError(f"Empty image bytes for {name}")
            out_base.parent.mkdir(parents=True, exist_ok=True)
            ext = Path(item["filename"]).suffix or ".png"
            target = out_base.with_suffix(ext)
            target.write_bytes(img_bytes)
            print(f"[{name}] Saved -> {target} ({len(img_bytes)} bytes)")
            return target

    raise RuntimeError(f"No image output found in history for {name}")


if __name__ == "__main__":
    KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)
    saved_files = []
    for name, prompt in KEYFRAME_PROMPTS.items():
        saved_files.append(generate_keyframe(name, prompt, KEYFRAMES_DIR / name))
    print("All keyframes generated:", [str(p) for p in saved_files])