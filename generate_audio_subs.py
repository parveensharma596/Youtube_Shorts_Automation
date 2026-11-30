import os
import site

# Add NVIDIA DLL search paths
for site_pkg in site.getsitepackages():
    nvidia_cublas_bin = os.path.join(site_pkg, "nvidia", "cublas", "bin")
    nvidia_cudnn_bin = os.path.join(site_pkg, "nvidia", "cudnn", "bin")
    if os.path.exists(nvidia_cublas_bin):
        os.add_dll_directory(nvidia_cublas_bin)
    if os.path.exists(nvidia_cudnn_bin):
        os.add_dll_directory(nvidia_cudnn_bin)

import json
from pathlib import Path
import asyncio
import re
import edge_tts
from faster_whisper import WhisperModel
import subprocess

# --- Configuration ---
SCRIPTS_DIR = Path("scripts_queue")
AUDIO_DIR = Path("audio_output")
SUB_DIR = Path("subtitles_output")

VOICE_NAME = "hi-IN-SwaraNeural"  # Ultra-realistic Hindi female neural voice

print("[Init] Loading Faster-Whisper (base on CPU)...")
whisper_model = WhisperModel("base", device="cpu", compute_type="int8")


def get_next_pending_script() -> Path | None:
    if not SCRIPTS_DIR.exists():
        return None
    for json_path in sorted(SCRIPTS_DIR.glob("day_*.json")):
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if data.get("status") in ("pending", "script_generated", "pending_render", None):
            return json_path
    return None


async def generate_edge_tts_sentences(text: str, final_wav_path: Path):
    """Splits text into complete sentences, generates Edge-TTS audio for each, and merges them."""
    # Split text by sentence boundaries (. | ? | ! | \n)
    sentences = [s.strip() for s in re.split(r'[.!?\n]+', text) if s.strip()]
    if not sentences:
        sentences = [text]

    temp_files = []
    temp_dir = final_wav_path.parent / "temp_audio_chunks"
    temp_dir.mkdir(parents=True, exist_ok=True)

    for idx, sentence in enumerate(sentences):
        temp_file = temp_dir / f"chunk_{idx:03d}.mp3"
        communicate = edge_tts.Communicate(sentence, VOICE_NAME)
        await communicate.save(str(temp_file))
        temp_files.append(temp_file)

    # Create ffmpeg concat file list
    concat_list_path = temp_dir / "concat_list.txt"
    with open(concat_list_path, "w", encoding="utf-8") as f:
        for tf in temp_files:
            f.write(f"file '{tf.resolve().as_posix()}'\n")

    # Merge chunks into final wav using ffmpeg
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_list_path),
        "-ar", "24000",
        "-ac", "1",
        str(final_wav_path)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # Cleanup temp files
    for tf in temp_files:
        try:
            tf.unlink()
        except:
            pass
    try:
        concat_list_path.unlink()
        temp_dir.rmdir()
    except:
        pass


def generate_srt_from_audio(wav_path: Path, srt_path: Path, script_text: str):
    """Generates clean phrase-level Hindi SRT timestamps forced to Devanagari."""
    segments, _ = whisper_model.transcribe(
        str(wav_path), 
        language="hi",
        initial_prompt=script_text,  # Forces Whisper to output Devanagari script
        word_timestamps=True
    )
    
    subtitles = []
    sub_index = 1
    
    for segment in segments:
        if not segment.words:
            start_str = format_srt_time(segment.start)
            end_str = format_srt_time(segment.end)
            subtitles.append(f"{sub_index}\n{start_str} --> {end_str}\n{segment.text.strip()}\n")
            sub_index += 1
            continue
            
        words = segment.words
        chunk_size = 5  # Groups into readable 5-word sentence phrases
        for i in range(0, len(words), chunk_size):
            chunk = words[i:i + chunk_size]
            start = chunk[0].start
            end = chunk[-1].end
            text = " ".join([w.word.strip() for w in chunk])
            
            start_str = format_srt_time(start)
            end_str = format_srt_time(end)
            
            subtitles.append(f"{sub_index}\n{start_str} --> {end_str}\n{text}\n")
            sub_index += 1

    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(subtitles))


def format_srt_time(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def process_audio_queue():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    SUB_DIR.mkdir(parents=True, exist_ok=True)

    script_path = get_next_pending_script()
    if not script_path:
        print("No pending scripts found in scripts_queue/ for audio generation.")
        return

    with open(script_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    day_num = data["day"]
    script_text = data["narration_text"]

    wav_path = AUDIO_DIR / f"day_{day_num:03d}_voice.wav"
    srt_path = SUB_DIR / f"day_{day_num:03d}_subs.srt"

    print(f"[Edge TTS] Generating sentence-by-sentence natural Hindi audio for {script_path.name}...")
    
    asyncio.run(generate_edge_tts_sentences(script_text, wav_path))
    print(f"  -> Saved WAV: {wav_path.name}")

    print(f"[Whisper] Generating Devanagari Hindi SRT timestamps...")
    generate_srt_from_audio(wav_path, srt_path, script_text)
    print(f"  -> Saved SRT: {srt_path.name}")

    data["status"] = "pending_render"
    data["wav_path"] = str(wav_path.resolve())
    data["srt_path"] = str(srt_path.resolve())

    with open(script_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\n[DONE] {script_path.name} processed successfully.")


if __name__ == "__main__":
    process_audio_queue()