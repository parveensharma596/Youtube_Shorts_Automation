import asyncio
import subprocess
from pathlib import Path
import edge_tts
from faster_whisper import WhisperModel

PROJECT_DIR = Path(r"D:\RamayanaShorts")
CLIPS_DIR = PROJECT_DIR / "jamvanta_clips"
OUT_DIR = PROJECT_DIR / "output_videos"
TEMP_DIR = PROJECT_DIR / "temp_jamvanta"

OUT_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

HINDI_VOICE = "hi-IN-MadhurNeural"
FINAL_MP4 = OUT_DIR / "jamvanta_short_1080x1920.mp4"
VOICE_WAV = TEMP_DIR / "jamvanta_voice.wav"
SRT_PATH = TEMP_DIR / "jamvanta_subs.srt"
CONCAT_LIST = TEMP_DIR / "clips_concat.txt"

SCENES = [
    {"clip": "lord_brahma.mp4", "text": "ब्रह्मा जी की जंभाई से जन्मे जामवंत।"},
    {"clip": "jamvanta.mp4", "text": "अद्भुत शक्ति और अपार बुद्धि के स्वामी।"},
    {"clip": "warrior_jamvanta.mp4", "text": "युगों-युगों तक अजेय रहने वाले महायोद्धा।"},
    {"clip": "jamvanata_with_spear.mp4", "text": "सत्य और मर्यादा के लिए सदैव तत्पर।"},
    {"clip": "jamvanta_vs_krishna_1.mp4", "text": "स्यामन्तक मणि के लिए श्रीकृष्ण से महायुद्ध।"},
    {"clip": "jamvanta_vs_krishna1.mp4", "text": "अंततः प्रभु को पहचान कर समर्पित हुए।"},
]


def run_cmd(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def get_media_duration(path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    out = subprocess.check_output(cmd, text=True, encoding="utf-8").strip()
    return float(out)


async def tts_with_retry(text: str, out_mp3: Path, retries: int = 5) -> None:
    for attempt in range(1, retries + 1):
        try:
            communicate = edge_tts.Communicate(text, HINDI_VOICE, rate="+8%")
            await communicate.save(str(out_mp3))
            if out_mp3.exists() and out_mp3.stat().st_size > 0:
                return
        except Exception as exc:
            if attempt == retries:
                raise
            wait_sec = attempt * 2
            print(f"TTS network drop ({exc}); retrying in {wait_sec}s ({attempt}/{retries})...")
            await asyncio.sleep(wait_sec)


async def generate_tts_and_per_scene_audio() -> float:
    scene_wavs: list[tuple[Path, float]] = []

    for idx, scene in enumerate(SCENES):
        clip_path = CLIPS_DIR / scene["clip"]
        if not clip_path.exists():
            raise FileNotFoundError(f"Missing clip: {clip_path}")

        seg_mp3 = TEMP_DIR / f"seg_{idx:02d}.mp3"
        seg_wav = TEMP_DIR / f"seg_{idx:02d}.wav"

        if not (seg_wav.exists() and seg_wav.stat().st_size > 0):
            print(f"[Scene {idx + 1}/6] Generating Hindi TTS...")
            await tts_with_retry(scene["text"], seg_mp3)
            run_cmd([
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(seg_mp3),
                "-ar", "48000", "-ac", "2", str(seg_wav),
            ])

        speech_dur = get_media_duration(seg_wav)
        target_dur = max(speech_dur + 0.15, 2.0)

        norm_clip = TEMP_DIR / f"norm_{idx:02d}.mp4"
        if not (norm_clip.exists() and norm_clip.stat().st_size > 0):
            print(f"[Scene {idx + 1}/6] Normalizing {scene['clip']} ({target_dur:.2f}s) via NVENC...")
            vf = (
                "scale=1080:1920:force_original_aspect_ratio=increase,"
                "crop=1080:1920,fps=30,setpts=PTS-STARTPTS"
            )
            run_cmd([
                "ffmpeg", "-y", "-loglevel", "error",
                "-stream_loop", "-1",
                "-i", str(clip_path),
                "-t", f"{target_dur:.3f}",
                "-vf", vf,
                "-an",
                "-c:v", "h264_nvenc",
                "-preset", "p4",
                "-rc", "vbr",
                "-cq", "20",
                "-pix_fmt", "yuv420p",
                str(norm_clip),
            ])

        scene_wavs.append((seg_wav, target_dur))

    with open(CONCAT_LIST, "w", encoding="utf-8") as f:
        for idx in range(len(SCENES)):
            p = (TEMP_DIR / f"norm_{idx:02d}.mp4").as_posix()
            f.write(f"file '{p}'\n")

    stitched_video = TEMP_DIR / "stitched_video.mp4"
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0",
        "-i", str(CONCAT_LIST),
        "-c", "copy",
        str(stitched_video),
    ])

    total_dur = get_media_duration(stitched_video)
    filter_parts = []
    inputs = []
    for idx, (seg_wav, _) in enumerate(scene_wavs):
        inputs.extend(["-i", str(seg_wav)])
        offset_ms = int(sum(d for _, d in scene_wavs[:idx]) * 1000)
        filter_parts.append(f"[{idx}:a]adelay={offset_ms}|{offset_ms}[a{idx}]")

    mix_inputs = "".join(f"[a{i}]" for i in range(len(scene_wavs)))
    filter_complex = (
        f"{';'.join(filter_parts)};"
        f"{mix_inputs}amix=inputs={len(scene_wavs)}:normalize=0[aout]"
    )
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[aout]",
        "-t", f"{total_dur:.3f}",
        "-ar", "48000", "-ac", "2",
        str(VOICE_WAV),
    ])

    return total_dur


def format_srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h = ms // 3_600_000
    ms %= 3_600_000
    m = ms // 60_000
    ms %= 60_000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def generate_subtitles_cpu() -> None:
    model = WhisperModel("base", device="cpu", compute_type="int8")
    hindi_prompt = " ".join(sc.get("text", "") for sc in SCENES).strip() or (
        "?? ?????? ?? ??? ??? ?????? ?????? ?? ???? ??????? ?? ?? ????? ?? ????"
    )
    segments, _ = model.transcribe(
        str(VOICE_WAV),
        language="hi",
        initial_prompt=hindi_prompt,
        beam_size=5,
        vad_filter=True,
    )

    lines: list[str] = []
    index = 1
    for seg in segments:
        txt = seg.text.strip()
        if not txt:
            continue
        lines.append(f"{index}\n{format_srt_time(seg.start)} --> {format_srt_time(seg.end)}\n{txt}\n")
        index += 1

    if not lines:
        cursor = 0.0
        step = get_media_duration(VOICE_WAV) / max(len(SCENES), 1)
        for i, sc in enumerate(SCENES, 1):
            lines.append(
                f"{i}\n{format_srt_time(cursor)} --> {format_srt_time(cursor + step)}\n{sc['text']}\n"
            )
            cursor += step

    with open(SRT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def render_final_short() -> None:
    stitched_video = TEMP_DIR / "stitched_video.mp4"
    srt_escaped = SRT_PATH.as_posix().replace(":", "\\:")

    force_style = (
        "PlayResX=1080,PlayResY=1920,"
        "FontName=Nirmala UI,FontSize=44,Bold=1,"
        "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
        "BorderStyle=1,Outline=3,Shadow=1,Alignment=2,MarginV=220"
    )
    vf = f"subtitles='{srt_escaped}':charenc=UTF-8:force_style='{force_style}'"

    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(stitched_video),
        "-i", str(VOICE_WAV),
        "-vf", vf,
        "-c:v", "h264_nvenc",
        "-preset", "p4",
        "-rc", "vbr",
        "-cq", "19",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(FINAL_MP4),
    ])


async def main() -> None:
    print("Generating Hindi narration and aligning clips...")
    await generate_tts_and_per_scene_audio()
    print("Generating SRT subtitles via faster-whisper (CPU int8)...")
    generate_subtitles_cpu()
    print("Rendering final 1080x1920 30fps Short via NVENC...")
    render_final_short()
    print(f"Done! Output saved to: {FINAL_MP4}")


if __name__ == "__main__":
    asyncio.run(main())
