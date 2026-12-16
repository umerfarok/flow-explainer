"""Read-only export checks. Requires Python 3.10+, ffmpeg and ffprobe on PATH."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("film", type=Path)
    p.add_argument("--seconds", type=float, required=True, help="Expected runtime")
    p.add_argument("--shot", type=float, default=8, help="Sampling interval per row in seconds")
    p.add_argument("--out", type=Path, required=True, help="New directory for review images")
    a = p.parse_args()
    if any(not math.isfinite(x) or x <= 0 for x in (a.seconds, a.shot)):
        p.error("Use positive finite durations")
    if not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
        p.error("Install ffmpeg and ffprobe to run this local check")
    film = str(a.film.resolve(strict=True))
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_format",
                                     "-show_streams", "-of", "json", film])
    info = json.loads(probe)
    duration = float(info["format"]["duration"])
    streams = info["streams"]
    video = next((x for x in streams if x["codec_type"] == "video"
                  and not x.get("disposition", {}).get("attached_pic")), None)
    audio = next((x for x in streams if x["codec_type"] == "audio"), None)
    if not video or not audio:
        p.error("Expected a film with both video and audio")
    for track in (info["format"], video, audio):
        if "duration" in track and abs(float(track["duration"]) - a.seconds) > 0.25:
            p.error(f"Duration {track['duration']}s differs from expected {a.seconds}s")
    if a.out.exists():
        p.error("Use a new review directory to preserve earlier checks")
    a.out.mkdir(parents=True)
    print(f"{duration:.2f}s | {video['width']}x{video['height']} | "
          f"{video['codec_name']} / {audio['codec_name']}")
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    subprocess.run(cmd + ["-i", film, "-map", f"0:{video['index']}", "-map",
                           f"0:{audio['index']}", "-f", "null", "-"], check=True)
    # Four motion samples per row, eight rows per page. Pad the final partial page.
    count = math.ceil(duration / a.shot)
    sampling = (f"tpad=stop_mode=clone:stop_duration={a.shot},fps=4/{a.shot},"
                f"trim=end_frame={count*4},scale=296:296:force_original_aspect_ratio=decrease,"
                "scale=trunc(iw/2)*2:trunc(ih/2)*2,tile=4x8:padding=3")
    subprocess.run(cmd + ["-i", film, "-map", f"0:{video['index']}", "-vf", sampling,
                           str(a.out / "motion-%03d.jpg")], check=True)
    for label, fraction in (("early", .15), ("middle", .5), ("late", .95)):
        start = duration - min(a.shot, duration) * (1 - fraction)
        dest = a.out / f"closing-{label}.png"
        subprocess.run(cmd + ["-ss", str(start), "-i", film, "-map", f"0:{video['index']}",
                               "-frames:v", "1", "-update", "1", str(dest)], check=True)
        if not dest.is_file():
            p.error(f"No frame at {start:.2f}s")
    if len(list(a.out.glob("motion-*.jpg"))) != math.ceil(count / 8):
        p.error("Incomplete review sheets")
    h = hashlib.sha256()
    with open(film, "rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            h.update(chunk)
    print("SHA256", h.hexdigest())
    print("Decoded successfully. Inspect sheets and closing frames, then listen through every cut.")


if __name__ == "__main__":
    main()
