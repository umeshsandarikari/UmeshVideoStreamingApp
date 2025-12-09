import subprocess
import os
from pathlib import Path

def transcode_to_mp4(input_path, output_path):
    # Convert to MP4 H.264 and AAC audio
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        output_path
    ]
    subprocess.run(cmd, check=True)
    return output_path

def generate_thumbnail(input_path, thumb_path, time="00:00:01"):
    cmd = ["ffmpeg", "-y", "-ss", time, "-i", input_path, "-frames:v", "1", thumb_path]
    subprocess.run(cmd, check=True)
    return thumb_path

def get_metadata(input_path):
    # get width, height, duration using ffprobe
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,duration",
        "-of", "default=noprint_wrappers=1:nokey=1", input_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    out = res.stdout.strip().splitlines()
    if len(out) >= 3:
        return {"width": int(out[0]), "height": int(out[1]), "duration": float(out[2])}
    return {}
