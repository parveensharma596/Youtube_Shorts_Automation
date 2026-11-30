import json
import shutil
import subprocess
import wave
from pathlib import Path

QUEUE_JSON = Path(r"D:\RamayanaShorts\scripts_queue\day_001.json")
KEYFRAMES_DIR = Path(r"D:\RamayanaShorts\temp_scenes\day_001\keyframes")
WORK_DIR = Path(r"D:\RamayanaShorts\temp_scenes\day_001\rendered_segments")
OUT_VIDEO = Path(r"D:\RamayanaShorts\output_videos\day_001_short.mp4")

FPS = 30
OUT_W = 1080
OUT_H = 1920


def get_wav_duration(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        return frames / float(rate)


def find_keyframes() -> list[Path]:
    preferred = [
        "kf_01_sulochana_palace",
        "kf_02_meghnad_valor",
        "kf_03_mandodari_grief",
    ]
    found = []
    for stem in preferred:
        matches = sorted(KEYFRAMES_DIR.glob(f"{stem}.*"))
        valid = [p for p in matches if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"} and p.stat().st_size > 0]
        if not valid:
            raise FileNotFoundError(f"Missing or empty keyframe for {stem} in {KEYFRAMES_DIR}")
        found.append(valid[0])
    return found


def escape_srt_path(srt_path: Path) -> str:
    # Escape drive colon and backslashes for FFmpeg subtitles filter on Windows
    s = srt_path.resolve().as_posix()
    return s.replace(":", "\\:")


def main() -> None:
    data = json.loads(QUEUE_JSON.read_text(encoding="utf-8"))
    wav_path = Path(data.get("wav_path", r"D:\RamayanaShorts\audio_output\day_001_voice.wav"))
    srt_path = Path(data.get("srt_path", r"D:\RamayanaShorts\subtitles_output\day_001_subs.srt"))

    if not wav_path.exists() or wav_path.stat().st_size == 0:
        raise FileNotFoundError(f"Missing or empty WAV: {wav_path}")
    if not srt_path.exists() or srt_path.stat().st_size == 0:
        raise FileNotFoundError(f"Missing or empty SRT: {srt_path}")

    keyframes = find_keyframes()
    total_dur = get_wav_duration(wav_path)
    seg_dur = total_dur / len(keyframes)
    seg_frames = max(1, round(seg_dur * FPS))

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_VIDEO.parent.mkdir(parents=True, exist_ok=True)

    if OUT_VIDEO.exists():
        backup = OUT_VIDEO.with_name(f"{OUT_VIDEO.stem}_prev{OUT_VIDEO.suffix}")
        shutil.copy2(OUT_VIDEO, backup)
        print(f"Backed up existing video to {backup}")

    seg_files = []
    for idx, kf in enumerate(keyframes, start=1):
        seg_out = WORK_DIR / f"seg_{idx:02d}.mp4"
        # Upscale/pad cleanly to 1080x1920 and apply subtle smooth zoom without blur
        vf = (
            f"scale={OUT_W}:{OUT_H}:force_original_aspect_ratio=increase,"
            f"crop={OUT_W}:{OUT_H},"
            f"zoompan=z='min(zoom+0.0008,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={seg_frames}:s={OUT_W}x{OUT_H}:fps={FPS},"
            f"format=yuv420p"
        )
        cmd = [
            "ffmpeg", "-y",
            "-loop", "1",
            "-i", str(kf),
            "-vf", vf,
            "-t", f"{seg_dur:.3f}",
            "-c:v", "h264_nvenc",
            "-preset", "p4",
            "-b:v", "6M",
            "-pix_fmt", "yuv420p",
            str(seg_out),
        ]
        print(f"Rendering segment {idx}/{len(keyframes)}: {seg_out.name} ({seg_dur:.2f}s)")
        subprocess.run(cmd, check=True)
        seg_files.append(seg_out)

    concat_list = WORK_DIR / "concat_list.txt"
    concat_lines = [f"file '{p.resolve().as_posix()}'" for p in seg_files]
    concat_list.write_text("\n".join(concat_lines), encoding="utf-8")

    stitched_no_subs = WORK_DIR / "stitched_no_subs.mp4"
    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_list),
        "-i", str(wav_path),
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(stitched_no_subs),
    ], check=True)

    srt_escaped = escape_srt_path(srt_path)
    sub_filter = f"subtitles='{srt_escaped}':force_style='FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,BorderStyle=3,Outline=2,Shadow=1,MarginV=140'"

    subprocess.run([
        "ffmpeg", "-y",
        "-i", str(stitched_no_subs),
        "-vf", sub_filter,
        "-c:v", "h264_nvenc",
        "-preset", "p4",
        "-b:v", "6M",
        "-c:a", "copy",
        str(OUT_VIDEO),
    ], check=True)

    print(f"Final video ready: {OUT_VIDEO} ({OUT_VIDEO.stat().st_size} bytes)")


if __name__ == "__main__":
    main()