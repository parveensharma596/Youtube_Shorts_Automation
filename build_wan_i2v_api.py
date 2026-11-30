import json
from pathlib import Path

out_path = Path(r"D:\RamayanaShorts\wan_i2v_api.json")

api_workflow = {
    "1": {
        "class_type": "UnetLoaderGGUF",
        "inputs": {
            "unet_name": "wan2.1-i2v-14b-480p-Q3_K_M.gguf",
        },
    },
    "2": {
        "class_type": "CLIPLoader",
        "inputs": {
            "clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors",
            "type": "wan",
            "device": "default",
        },
    },
    "3": {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "text": "Subtle cinematic motion, gentle blinking, slow breathing, flickering oil lamps, golden dust motes drifting in air, vertical 9:16 framing, photorealistic",
            "clip": ["2", 0],
        },
    },
    "4": {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "text": "static image, frozen, blurry, distorted face, extra limbs, watermark, text, low quality, fast erratic movement",
            "clip": ["2", 0],
        },
    },
    "5": {
        "class_type": "LoadImage",
        "inputs": {
            "image": "kf_01_sulochana_palace.png",
        },
    },
    "6": {
        "class_type": "CLIPVisionLoader",
        "inputs": {
            "clip_name": "clip_vision_h.safetensors",
        },
    },
    "7": {
        "class_type": "CLIPVisionEncode",
        "inputs": {
            "crop": "center",
            "clip_vision": ["6", 0],
            "image": ["5", 0],
        },
    },
    "8": {
        "class_type": "VAELoader",
        "inputs": {
            "vae_name": "wan_2.1_vae.safetensors",
        },
    },
    "9": {
        "class_type": "WanImageToVideo",
        "inputs": {
            "width": 480,
            "height": 832,
            "length": 33,
            "batch_size": 1,
            "positive": ["3", 0],
            "negative": ["4", 0],
            "vae": ["8", 0],
            "clip_vision_output": ["7", 0],
            "start_image": ["5", 0],
        },
    },
    "10": {
        "class_type": "KSampler",
        "inputs": {
            "seed": 42,
            "steps": 20,
            "cfg": 6.0,
            "sampler_name": "uni_pc",
            "scheduler": "simple",
            "denoise": 1.0,
            "model": ["1", 0],
            "positive": ["9", 0],
            "negative": ["9", 1],
            "latent_image": ["9", 2],
        },
    },
    "11": {
        "class_type": "VAEDecode",
        "inputs": {
            "samples": ["10", 0],
            "vae": ["8", 0],
        },
    },
    "12": {
        "class_type": "VHS_VideoCombine",
        "inputs": {
            "frame_rate": 16,
            "loop_count": 0,
            "filename_prefix": "ramayana_wan_i2v",
            "format": "video/h264-mp4",
            "pingpong": False,
            "save_output": True,
            "images": ["11", 0],
        },
    },
}

out_path.write_text(json.dumps(api_workflow, indent=2), encoding="utf-8")
print(f"Saved API workflow to: {out_path}")