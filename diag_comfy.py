import json
import urllib.error
import urllib.request

info = json.loads(
    urllib.request.urlopen("http://127.0.0.1:8188/object_info/CheckpointLoaderSimple", timeout=15)
    .read()
    .decode()
)
ckpts = info["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
print("Available checkpoints in ComfyUI:", ckpts)

payload = {
    "prompt": {
        "3": {
            "class_type": "KSampler",
            "inputs": {
                "seed": 10001,
                "steps": 28,
                "cfg": 7.5,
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
            "inputs": {"ckpt_name": "dreamshaperXL_alpha2Xl10.safetensors"},
        },
        "5": {
            "class_type": "EmptyLatentImage",
            "inputs": {"width": 768, "height": 1344, "batch_size": 1},
        },
        "6": {
            "class_type": "CLIPTextEncode",
            "inputs": {
                "text": "2d cartoon illustration, japanese anime style, Rama prince in forest",
                "clip": ["4", 1],
            },
        },
        "7": {
            "class_type": "CLIPTextEncode",
            "inputs": {
                "text": "photorealistic, real person, 3d render, blurry",
                "clip": ["4", 1],
            },
        },
        "8": {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["3", 0], "vae": ["4", 2]},
        },
        "9": {
            "class_type": "SaveImage",
            "inputs": {
                "filename_prefix": "ramayana_chars/test_rama",
                "images": ["8", 0],
            },
        },
    }
}

req = urllib.request.Request(
    "http://127.0.0.1:8188/prompt",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)
try:
    with urllib.request.urlopen(req, timeout=15) as r:
        print("Queued OK:", r.read().decode())
except urllib.error.HTTPError as e:
    print("HTTP Error:", e.code)
    print(e.read().decode("utf-8", errors="replace"))
