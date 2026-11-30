import json
import os
import sys
import time
import urllib.parse
import urllib.request
import uuid

COMFY_URL = "http://127.0.0.1:8188"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "ramayana_precise_anime.json")
OUTPUT_DIR = os.path.join(BASE_DIR, "character_assets")
CHECKPOINT_NAME = "dreamshaperXL10_alpha2Xl10.safetensors"


def build_workflow(positive_text: str, negative_text: str, seed: int, prefix: str) -> dict:
    return {
        "3": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": 28,
                "cfg": 8.0,
                "sampler_name": "dpmpp_2m",
                "scheduler": "karras",
                "denoise": 1.0,
                "model": ["4", 0],
                "positive": ["6", 0],
                "negative": ["7", 0],
                "latent_image": ["5", 0],
            },
        },
        "4": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {"ckpt_name": CHECKPOINT_NAME},
        },
        "5": {
            "class_type": "EmptyLatentImage",
            "inputs": {"width": 768, "height": 1344, "batch_size": 1},
        },
        "6": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": positive_text, "clip": ["4", 1]},
        },
        "7": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": negative_text, "clip": ["4", 1]},
        },
        "8": {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["3", 0], "vae": ["4", 2]},
        },
        "9": {
            "class_type": "SaveImage",
            "inputs": {"filename_prefix": f"ramayana_chars/{prefix}", "images": ["8", 0]},
        },
    }


def queue_prompt(workflow: dict, client_id: str) -> str:
    payload = json.dumps({"prompt": workflow, "client_id": client_id}).encode("utf-8")
    req = urllib.request.Request(
        f"{COMFY_URL}/prompt",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))["prompt_id"]


def wait_and_download(prompt_id: str, dest_path: str, timeout_sec: int = 300) -> None:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        with urllib.request.urlopen(f"{COMFY_URL}/history/{prompt_id}", timeout=30) as resp:
            history = json.loads(resp.read().decode("utf-8"))
            if prompt_id in history:
                outputs = history[prompt_id].get("outputs", {})
                for node_out in outputs.values():
                    images = node_out.get("images", [])
                    if images:
                        img = images[0]
                        query = urllib.parse.urlencode(
                            {
                                "filename": img["filename"],
                                "subfolder": img.get("subfolder", ""),
                                "type": img.get("type", "output"),
                            }
                        )
                        with urllib.request.urlopen(f"{COMFY_URL}/view?{query}", timeout=30) as img_resp:
                            with open(dest_path, "wb") as f:
                                f.write(img_resp.read())
                        return
                raise RuntimeError(f"Prompt {prompt_id} finished without image output.")
        time.sleep(1.5)
    raise TimeoutError(f"Timed out waiting for {prompt_id}")


def main() -> None:
    if not os.path.exists(DATA_PATH):
        print(f"Missing prompt file: {DATA_PATH}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    style_prefix = data["style_prefix"]
    negative_prompt = data["negative_prompt"]
    characters = data["characters"]
    client_id = str(uuid.uuid4())

    total = sum(len(c["prompts"]) for c in characters)
    count = 0

    for char in characters:
        slug = char["slug"]
        for idx, prompt_body in enumerate(char["prompts"], start=1):
            count += 1
            out_name = f"{slug}_{idx}.png"
            dest_path = os.path.join(OUTPUT_DIR, out_name)

            if os.path.exists(dest_path):
                print(f"[{count}/{total}] Skipping existing {out_name}")
                continue

            full_positive = style_prefix + prompt_body
            seed = 10000 + count
            workflow = build_workflow(full_positive, negative_prompt, seed, f"{slug}_{idx}")

            print(f"[{count}/{total}] Generating {out_name} ...")
            try:
                prompt_id = queue_prompt(workflow, client_id)
                wait_and_download(prompt_id, dest_path)
                print(f"    -> Saved {dest_path}")
            except Exception as exc:
                print(f"    !! Failed {out_name}: {exc}", file=sys.stderr)


if __name__ == "__main__":
    main()
