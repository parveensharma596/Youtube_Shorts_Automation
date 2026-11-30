cd D:\RamayanaShorts
@'
import argparse
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

COMFY_URL = "http://127.0.0.1:8188"
COMFY_OUTPUT_DIR = Path(r"D:\comfyui folder\ComfyUI (2)\ComfyUI\output")
T2V_WORKFLOW_PATH = Path(r"D:\comfy text to video\t2v_api.json")
PROJECT_DIR = Path(r"D:\RamayanaShorts")


def post_prompt(graph: dict) -> str:
    payload = json.dumps({"prompt": graph}).encode("utf-8")
    req = urllib.request.Request(
        f"{COMFY_URL}/prompt",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("node_errors"):
        raise RuntimeError(f"ComfyUI node validation errors: {data['node_errors']}")
    return data["prompt_id"]


def wait_for_output(prompt_id: str, timeout_sec: int = 900) -> Path:
    start = time.time()
    while time.time() - start < timeout_sec:
        with urllib.request.urlopen(f"{COMFY_URL}/history/{prompt_id}") as resp:
            history = json.loads(resp.read().decode("utf-8"))
        if prompt_id in history:
            entry = history[prompt_id]
            status = entry.get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI runtime error on {prompt_id}: {status}")
            outputs = entry.get("outputs", {})
            for node_out in outputs.values():
                for key in ("gifs", "images", "videos"):
                    items = node_out.get(key, [])
                    if items:
                        info = items[0]
                        sub = info.get("subfolder", "")
                        fname = info["filename"]
                        return (COMFY_OUTPUT_DIR / sub / fname) if sub else (COMFY_OUTPUT_DIR / fname)
        time.sleep(3)
    raise TimeoutError(f"Timed out waiting for ComfyUI prompt {prompt_id}")


def convert_to_mp4(src: Path, dst_mp4: Path) -> None:
    dst_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-i", str(src),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
        str(dst_mp4),
    ]
    subprocess.run(cmd, check=True)


def generate_scenes(day_str: str, data: dict, length: int = 81, steps: int = 20, cfg: float = 5.5) -> None:
    base_graph = json.loads(T2V_WORKFLOW_PATH.read_text(encoding="utf-8"))
    clips_dir = PROJECT_DIR / "temp_scenes" / day_str / "i2v_clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    for idx, scene in enumerate(data.get("scenes", []), start=1):
        out_mp4 = clips_dir / f"clip_{idx:02d}.mp4"
        if out_mp4.exists() and out_mp4.stat().st_size > 0:
            print(f"[Scene {idx}] Already exists, skipping: {out_mp4.name}")
            continue

        graph = json.loads(json.dumps(base_graph))
        graph["4"]["inputs"]["text"] = scene["t2v_prompt"]
        graph["6"]["inputs"]["width"] = 480
        graph["6"]["inputs"]["height"] = 832
        graph["6"]["inputs"]["length"] = length
        graph["7"]["inputs"]["steps"] = steps
        graph["7"]["inputs"]["cfg"] = cfg
        graph["7"]["inputs"]["seed"] = 100 + idx
        graph["9"]["inputs"]["filename_prefix"] = f"{day_str}_scene_{idx:02d}"

        print(f"[Scene {idx}/5] Queuing in ComfyUI: {scene.get('hindi_visual', '')}")
        prompt_id = post_prompt(graph)
        raw_out = wait_for_output(prompt_id)
        print(f"[Scene {idx}/5] Rendered {raw_out.name} -> converting to {out_mp4.name}")
        convert_to_mp4(raw_out, out_mp4)


def main():
    parser = argparse.ArgumentParser(description="Automated end-to-end Ramayana Short pipeline.")
    parser.add_argument("--day", type=str, default="day_001", help="Queue name, e.g. day_001")
    parser.add_argument("--length", type=int, default=81, help="Frames per scene (4n+1, e.g. 33 or 81)")
    parser.add_argument("--skip-render", action="store_true", help="Stop after generating audio, subs, and clips so you can proofread SRT first")
    args = parser.parse_args()

    json_path = PROJECT_DIR / "scripts_queue" / f"{args.day}.json"
    if not json_path.exists():
        raise FileNotFoundError(f"Missing queue file: {json_path}")

    data = json.loads(json_path.read_text(encoding="utf-8"))

    # Step 1: Generate Hindi voiceover & SRT subtitles via existing script
    audio_script = PROJECT_DIR / "generate_audio_subs.py"
    if audio_script.exists():
        print("=== Step 1: Generating Audio & Subtitles ===")
        subprocess.run([sys.executable, str(audio_script), "--day", args.day], check=True)
    else:
        print("Warning: generate_audio_subs.py not found; ensure audio_output and subtitles_output exist.")

    # Step 2: Generate all 5 Wan 2.1 T2V scene clips automatically
    print("=== Step 2: Generating 5 ComfyUI Video Scenes ===")
    generate_scenes(args.day, data, length=args.length)

    if args.skip_render:
        print(f"Paused before render. Proofread subtitles_output/{args.day}_subs.srt, then run render_video.py.")
        return

    # Step 3: Stitch clips + burn subtitles into final 1080x1920 Short
    render_script = PROJECT_DIR / "render_video.py"
    if render_script.exists():
        print("=== Step 3: Rendering Final Short ===")
        subprocess.run([sys.executable, str(render_script), "--day", args.day], check=True)


if __name__ == "__main__":
    main()
'@ | Set-Content -Path "D:\RamayanaShorts\run_day_pipeline.py" -Encoding UTF8