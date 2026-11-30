import json
import random
import shutil
import time
import urllib.parse
import urllib.request
from pathlib import Path

COMFY_URL = "http://127.0.0.1:8188"
API_JSON_PATH = Path(r"D:\RamayanaShorts\wan_i2v_api.json")
KEYFRAMES_DIR = Path(r"D:\RamayanaShorts\temp_scenes\day_001\keyframes")
OUT_CLIPS_DIR = Path(r"D:\RamayanaShorts\temp_scenes\day_001\i2v_clips")
COMFY_INPUT_DIR = Path(r"C:\Users\parve\AppData\Local\Comfy-Desktop\ComfyUI-Shared\input")

SCENES = [
    {
        "filename": "kf_01_sulochana_palace.png",
        "out_name": "clip_01.mp4",
        "prompt": "Subtle cinematic motion, gentle blinking, slow breathing, flickering golden palace oil lamps, soft silk drapery swaying, vertical 9:16 framing, photorealistic",
    },
    {
        "filename": "kf_02_meghnad_valor.png",
        "out_name": "clip_02.mp4",
        "prompt": "Subtle cinematic motion, warrior chest rising with deep breath, glowing golden bow aura pulsing, embers and dust motes drifting in air, vertical 9:16 framing, photorealistic",
    },
    {
        "filename": "kf_03_mandodari_grief.png",
        "out_name": "clip_03.mp4",
        "prompt": "Subtle cinematic motion, sorrowful gentle head movement, flickering warm torchlight, drifting ash particles in twilight air, vertical 9:16 framing, photorealistic",
    },
]


def post_prompt(workflow: dict) -> str:
    payload = json.dumps({"prompt": workflow}).encode("utf-8")
    req = urllib.request.Request(
        f"{COMFY_URL}/prompt",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "error" in data:
        raise RuntimeError(f"ComfyUI prompt error: {data}")
    return data["prompt_id"]


def wait_for_completion(prompt_id: str) -> dict:
    while True:
        with urllib.request.urlopen(f"{COMFY_URL}/history/{prompt_id}") as resp:
            history = json.loads(resp.read().decode("utf-8"))
        if prompt_id in history:
            entry = history[prompt_id]
            status = entry.get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI execution failed: {status}")
            return entry
        time.sleep(3)


def download_output_video(history_entry: dict, dest_path: Path) -> None:
    outputs = history_entry.get("outputs", {})
    for node_output in outputs.values():
        for key in ("gifs", "videos"):
            for item in node_output.get(key, []):
                filename = item["filename"]
                subfolder = item.get("subfolder", "")
                ftype = item.get("type", "output")
                params = urllib.parse.urlencode(
                    {"filename": filename, "subfolder": subfolder, "type": ftype}
                )
                with urllib.request.urlopen(f"{COMFY_URL}/view?{params}") as resp:
                    dest_path.write_bytes(resp.read())
                return
    raise RuntimeError(f"No video output found in ComfyUI history: {outputs}")


def main() -> None:
    if not API_JSON_PATH.exists():
        raise FileNotFoundError(f"Missing {API_JSON_PATH}. Run build_wan_i2v_api.py first.")

    OUT_CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    COMFY_INPUT_DIR.mkdir(parents=True, exist_ok=True)
    base_workflow = json.loads(API_JSON_PATH.read_text(encoding="utf-8"))

    for idx, scene in enumerate(SCENES, start=1):
        src_img = KEYFRAMES_DIR / scene["filename"]
        if not src_img.exists():
            raise FileNotFoundError(f"Missing keyframe: {src_img}")
        staged_name = f"ramayana_{src_img.name}"
        shutil.copy2(src_img, COMFY_INPUT_DIR / staged_name)

        wf = json.loads(json.dumps(base_workflow))
        wf["3"]["inputs"]["text"] = scene["prompt"]
        wf["5"]["inputs"]["image"] = staged_name
        wf["10"]["inputs"]["seed"] = random.randint(1, 2**31 - 1)

        print(f"[{idx}/3] Animating {src_img.name} -> {scene['out_name']} ...")
        prompt_id = post_prompt(wf)
        entry = wait_for_completion(prompt_id)

        out_file = OUT_CLIPS_DIR / scene["out_name"]
        download_output_video(entry, out_file)
        size_mb = out_file.stat().st_size / (1024 * 1024)
        print(f"      Saved {out_file} ({size_mb:.2f} MB)")

    print("All 3 animated I2V clips ready!")


if __name__ == "__main__":
    main()