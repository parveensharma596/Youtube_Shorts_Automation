import os
import glob
import json
import subprocess

# Define paths
BASE_DIR = r"D:\RamayanaShorts"
QUEUE_DIR = os.path.join(BASE_DIR, "scripts_queue")
AUDIO_DIR = os.path.join(BASE_DIR, "audio_output")
SUB_DIR = os.path.join(BASE_DIR, "subtitles_output")  # <--- Point to subtitles_output folder
OUTPUT_DIR = os.path.join(BASE_DIR, "output_videos")
BG_DIR = os.path.join(BASE_DIR, "bg_loops")

os.makedirs(OUTPUT_DIR, exist_ok=True)

def find_ready_script():
    """Finds the first script JSON in the queue ready for rendering."""
    pattern = os.path.join(QUEUE_DIR, "*.json")
    for filepath in glob.glob(pattern):
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Accept both status strings to prevent mismatches
        if data.get("status") in ["audio_ready", "pending_render"]:
            return filepath, data
    return None, None

def get_audio_duration(audio_path):
    """Gets exact audio duration using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error", 
        "-show_entries", "format=duration", 
        "-of", "default=noprint_wrappers=1:nokey=1", 
        audio_path
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        return float(result.stdout.strip())
    except ValueError:
        return 30.0 # Default fallback

def render_short():
    script_path, data = find_ready_script()
    if not script_path:
        print("[-] No 'audio_ready' scripts found in scripts_queue/")
        return

    day_id = data.get("day_id", "day_001")
    audio_path = os.path.join(AUDIO_DIR, f"{day_id}_voice.wav")
    srt_path = os.path.join(SUB_DIR, f"{day_id}_subs.srt")     # <--- Points to your subtitle folder
    output_path = os.path.join(OUTPUT_DIR, f"{day_id}_short.mp4")

    if not os.path.exists(audio_path) or not os.path.exists(srt_path):
        print(f"[-] Missing audio or SRT files for {day_id}")
        return

    duration = get_audio_duration(audio_path)
    print(f"[+] Rendering {day_id} | Duration: {duration:.2f}s")

    # Pick a random background loop if available, otherwise generate gradient
    bg_files = glob.glob(os.path.join(BG_DIR, "*.mp4")) + glob.glob(os.path.join(BG_DIR, "*.mov"))
    
    # Escape path for FFmpeg filter syntax
    escaped_srt = srt_path.replace('\\', '/').replace(':', '\\:')

    if bg_files:
        bg_loop = bg_files[0] # Can randomize using random.choice(bg_files)
        print(f"[+] Using background loop: {os.path.basename(bg_loop)}")
        
        # FFmpeg command with NVENC hardware acceleration and background loop overlay
        cmd = [
            "ffmpeg", "-y",
            "-stream_loop", "-1", "-i", bg_loop,
            "-i", audio_path,
            "-filter_complex",
            f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,boxblur=luma_radius=15:luma_power=1[bg];"
            f"[bg]subtitles='{escaped_srt}':force_style='FontName=Arial,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H80000000,BorderStyle=3,Outline=2,Shadow=1,Alignment=2,MarginV=50'[v]",
            "-map", "[v]",
            "-map", "1:a",
            "-c:v", "h264_nvenc",
            "-preset", "p4",
            "-b:v", "6M",
            "-c:a", "aac",
            "-b:a", "192k",
            "-t", str(duration),
            output_path
        ]
    else:
        print("[+] No background loop found. Generating stylized dark gradient background.")
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", f"color=c=0x111111:s=1080x1920:d={duration}",
            "-i", audio_path,
            "-filter_complex",
            f"[0:v]subtitles='{escaped_srt}':force_style='FontName=Arial,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H80000000,BorderStyle=3,Outline=2,Shadow=1,Alignment=2,MarginV=50'[v]",
            "-map", "[v]",
            "-map", "1:a",
            "-c:v", "h264_nvenc",
            "-preset", "p4",
            "-b:v", "6M",
            "-c:a", "aac",
            "-b:a", "192k",
            "-t", str(duration),
            output_path
        ]

    print("[+] Executing FFmpeg NVENC render...")
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    if result.returncode == 0:
        print(f"[SUCCESS] Video rendered successfully: {output_path}")
        # Update script status to rendered
        data["status"] = "rendered"
        with open(script_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    else:
        print("[-] FFmpeg Rendering Error:")
        print(result.stderr[-1000:]) # Print last 1000 chars of error

if __name__ == "__main__":
    render_short()