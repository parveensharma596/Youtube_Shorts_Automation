import json
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "ramayana_precise_anime.json")
BATCH_PATH = os.path.join(BASE_DIR, "batch_generate_characters.py")

HEAVY_CARTOON_PREFIX = (
    "(2d cartoon illustration:1.35), (japanese anime style:1.35), (cel shaded:1.3), "
    "(bold clean black ink lineart:1.25), (flat 2d animation frame:1.25), "
    "large expressive cartoon eyes, simplified stylized cartoon face, vibrant 2d colors, "
    "vertical 9:16 cartoon key visual, "
)

HEAVY_CARTOON_NEGATIVE = (
    "(photorealistic:1.45), (photograph:1.45), (real person:1.45), (live action:1.4), "
    "(realistic skin texture:1.4), (skin pores:1.4), (real world:1.35), (3d render:1.35), "
    "(unreal engine:1.35), (cgi:1.35), (blender:1.3), (semi-realistic:1.35), "
    "(hyperdetailed skin:1.35), blurry, lowres, bad anatomy, extra fingers, missing fingers, "
    "fused fingers, extra limbs, distorted face, ugly, watermark, text, signature, modern clothes, cropped"
)

REALISM_WORDS = [
    r"\bchiseled jawline\b",
    r"\bmuscular\b",
    r"\bweathered\b",
    r"\bbattle-scarred\b",
    r"\btextured\b",
    r"\bphoto\b",
    r"\blive action\b",
    r"\bmasterpiece,\s*best quality,\s*",
]


def strip_old_prefixes(text: str) -> str:
    # Remove previously prepended style prefixes so weights don't duplicate
    idx = text.rfind("portrait composition, ")
    if idx != -1:
        text = text[idx + len("portrait composition, "):]
    idx2 = text.rfind("cartoon frame, ")
    if idx2 != -1:
        text = text[idx2 + len("cartoon frame, "):]
    for pat in REALISM_WORDS:
        text = re.sub(pat, "stylized cartoon", text, flags=re.IGNORECASE)
    return HEAVY_CARTOON_PREFIX + text.strip()


def main() -> None:
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    data["style_prefix"] = ""  # Already baked directly into each prompt with weights
    data["negative_prompt"] = HEAVY_CARTOON_NEGATIVE

    for char in data.get("characters", []):
        char["prompts"] = [strip_old_prefixes(p) for p in char.get("prompts", [])]

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    with open(BATCH_PATH, "r", encoding="utf-8") as f:
        batch_src = f.read()

    batch_src = re.sub(
        r'CHECKPOINT_NAME\s*=\s*".*?"',
        'CHECKPOINT_NAME = "dreamshaperXL_alpha2Xl10.safetensors"',
        batch_src,
    )
    batch_src = re.sub(r'"cfg"\s*:\s*[0-9.]+', '"cfg": 8.0', batch_src)

    with open(BATCH_PATH, "w", encoding="utf-8") as f:
        f.write(batch_src)

    print("Updated JSON with weighted 2D cartoon/anime tags and set CFG to 8.0.")


if __name__ == "__main__":
    main()
