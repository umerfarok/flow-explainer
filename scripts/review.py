"""Read-only export checks. Requires Python 3.10+, ffmpeg and ffprobe on PATH."""
import argparse
from bisect import bisect_left, bisect_right
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess


def frame_times(film, index):
    # Resolve actual frame times so a variable frame rate cannot shift the pairs.
    result = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams",
        str(index), "-show_frames", "-show_entries", "frame=best_effort_timestamp_time",
        "-of", "json", film])
    timestamps = [float(f["best_effort_timestamp_time"]) for f in json.loads(result)["frames"]]
    if not timestamps or timestamps != sorted(timestamps):
        raise ValueError("Missing or unordered video frames")
    return [t - timestamps[0] for t in timestamps]


def join_sheets(film, index, cuts, folder, cmd, times):
    indices = []
    for cut in cuts:
        i = bisect_left(times, cut - 0.000001)
        if i <= 0 or i == len(times) or (indices and i - 1 <= indices[-1]):
            raise ValueError(f"Cannot sample distinct frames on both sides of {cut:g}s")
        indices.extend((i - 1, i))
    if not indices:
        return
    expr = "+".join(f"eq(n,{i})" for i in indices)
    vf = (f"select='{expr}',scale=320:320:force_original_aspect_ratio=decrease,"
          "scale=trunc(iw/2)*2:trunc(ih/2)*2,tile=2x6:padding=4")
    subprocess.run(cmd + ["-i", film, "-map", f"0:{index}", "-vf", vf,
        "-fps_mode", "passthrough", str(folder / "joins-%03d.jpg")], check=True)
    if len(list(folder.glob("joins-*.jpg"))) != math.ceil(len(cuts) / 6):
        raise ValueError("Incomplete join sheets")
    for n, second in enumerate(cuts):
        print(f"joins-{n//6+1:03d} row {n%6+1} | {second:g}s | before / after")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("film", type=Path)
    p.add_argument("--seconds", type=float, required=True, help="Expected runtime")
    p.add_argument("--shot", type=float, default=8, help="Sampling interval per row in seconds")
    p.add_argument("--closing", type=float, help="Actual end card length if different from --shot")
    p.add_argument("--out", type=Path, required=True, help="New directory for review images")
    p.add_argument("--max-silence", type=float, metavar="SECONDS",
                   help="Fail on audio below -50 dB for this long, including at the edges")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--joins", action="store_true", help="Inspect joins spaced by --shot")
    group.add_argument("--cuts", help="Comma-separated internal cut times in seconds")
    a = p.parse_args()
    quiet = 1.5 if a.max_silence is None else a.max_silence
    if not math.isfinite(quiet) or quiet < 0.001:
        p.error("Use a finite silence threshold of at least 0.001 seconds")
    if any(not math.isfinite(x) or x <= 0 for x in (a.seconds, a.shot)):
        p.error("Use positive finite durations")
    if a.closing is not None and (not math.isfinite(a.closing) or a.closing <= 0):
        p.error("Use a positive finite closing duration")
    if not a.film.is_file():
        p.error("Input film does not exist")
    if not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
        p.error("Install ffmpeg and ffprobe to run this local check")
    film = str(a.film.resolve(strict=True))
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_format",
                                     "-show_streams", "-of", "json", film])
    info = json.loads(probe)
    duration = float(info["format"]["duration"])
    if not math.isfinite(duration) or duration <= 0:
        p.error("No usable film duration")
    if a.closing is not None and a.closing > duration + 0.001:
        p.error("Closing duration exceeds the film")
    closing = min(duration, a.closing or a.shot)
    cuts = []
    if a.cuts is not None:
        try:
            cuts = [float(part) for part in a.cuts.split(",")]
        except ValueError:
            p.error("Use comma-separated seconds for --cuts")
        if cuts != sorted(set(cuts)) or not all(0 < t < duration for t in cuts):
            p.error("Use increasing, distinct cuts inside the film")
    elif a.joins:
        cuts = [n*a.shot for n in range(1, math.ceil(a.seconds / a.shot))
                if n*a.shot < min(duration, a.seconds) - 0.001]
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
    print(f"{duration:.2f}s | {video['width']}x{video['height']} | "
          f"{video['codec_name']} / {audio['codec_name']}")
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    # Use one decode pass to check both streams and surface sustained audio gaps.
    scan = subprocess.run(
        cmd + ["-loglevel", "info", "-nostats", "-i", film, "-map", f"0:{video['index']}",
               "-map", f"0:{audio['index']}", "-af",
               f"silencedetect=n=-50dB:d={quiet},ebur128=peak=true:framelog=verbose",
               "-f", "null", "-"], stderr=subprocess.PIPE, text=True, errors="replace")
    if scan.returncode:
        p.error("Decode failed. " + scan.stderr[-1200:])
    summary = scan.stderr.rsplit("Summary:", 1)[-1]
    loudness = re.search(r"\bI:\s+([-\d.]+|-inf) LUFS", summary)
    peak = re.search(r"Peak:\s+([-\d.]+|-inf) dBFS", summary)
    if not loudness or not peak:
        p.error("Could not measure audio. Check the FFmpeg ebur128 filter.")
    if float(peak[1]) <= -50:
        p.error("Audio track is silent or extremely quiet. Check narration and mix.")
    print(f"Integrated loudness {loudness[1]} LUFS | true peak {peak[1]} dBFS")
    gaps = re.findall(r"silence_start:\s+([-0-9.e+]+)", scan.stderr)
    for start in gaps:
        print(f"Listen for a quiet interval at {start}s (at least {quiet:g}s)")
    if gaps and a.max_silence is not None:
        p.error(f"Detected {len(gaps)} quiet interval(s) at the requested limit")
    try:
        times = frame_times(film, video["index"])
        a.out.mkdir(parents=True)
        if cuts:
            join_sheets(film, video["index"], cuts, a.out, cmd, times)
    except (KeyError, ValueError) as error:
        p.error(f"Frame timing check failed: {error}")
    # Four motion samples per row, eight rows per page. Pad the final partial page.
    count = math.ceil(duration / a.shot)
    sampling = (f"tpad=stop_mode=clone:stop_duration={a.shot},fps=4/{a.shot},"
                f"trim=end_frame={count*4},scale=296:296:force_original_aspect_ratio=decrease,"
                "scale=trunc(iw/2)*2:trunc(ih/2)*2,tile=4x8:padding=3")
    subprocess.run(cmd + ["-i", film, "-map", f"0:{video['index']}", "-vf", sampling,
                           str(a.out / "motion-%03d.jpg")], check=True)
    for label, fraction in (("early", .15), ("middle", .5), ("late", .95)):
        # Seek the frame displayed at the requested instant, even in the final frame.
        target = duration - closing * (1 - fraction)
        start = max(0.0, times[bisect_right(times, target) - 1] - 0.000002)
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
