import os
import subprocess

def ensure_dir(path: str):
    """
    Ensure the directory exists.
    """
    os.makedirs(path, exist_ok=True)

def write_concat_file(audio_segments: list, concat_file_path: str):
    """
    Write a FFmpeg concat file containing the audio segment filenames.
    Assumes all audio segments and concat file are in the same folder.
    """
    ensure_dir(os.path.dirname(concat_file_path))

    with open(concat_file_path, "w") as f:
        for seg in audio_segments:
            if not os.path.isfile(seg) or os.path.getsize(seg) == 0:
                continue
            filename = os.path.basename(seg)
            f.write(f"file '{filename}'\n")
    print(f"Written concat list to {concat_file_path}")

def run_ffmpeg_concat(concat_txt_path: str, output_path: str):
    """
    Run FFmpeg to concatenate audio segments into one output file.
    Assumes working directory is set correctly to the folder containing the concat file and segments.
    """
    working_dir = os.path.dirname(concat_txt_path)
    concat_file = os.path.basename(concat_txt_path)
    output_full_path = os.path.abspath(output_path)

    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", concat_file,
        "-ar", "44100", "-ac", "2", "-acodec", "libmp3lame",
        output_full_path
    ]

    print(f"Running ffmpeg concat in {working_dir}...")
    subprocess.run(cmd, cwd=working_dir, check=True)
    print(f"Concatenated audio saved at {output_full_path}")

def speedup_audio(input_path: str, output_path: str, factor: float = 1.15):
    """
    Apply speedup (tempo increase) to an audio file using FFmpeg.
    """
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-filter:a", f"atempo={factor}",
        "-ar", "44100", "-ac", "2", "-acodec", "libmp3lame",
        output_path
    ]

    print(f"Running ffmpeg speedup: {input_path} -> {output_path}")
    subprocess.run(cmd, check=True)
    print(f"Sped up audio saved at {output_path}")
