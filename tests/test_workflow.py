"""Exercise public command lines on a fictional brief and short synthetic media."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        self.brief = json.loads((ROOT / "references/example.json").read_text(encoding="utf8"))

    def cli(self, script, *args, ok=True):
        result = subprocess.run(
            [sys.executable, ROOT / "scripts" / script, *args],
            cwd=self.tmp, text=True, capture_output=True, errors="replace")
        detail = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0 if ok else 2, detail)
        return detail

    def plan(self, *args, **kwargs):
        (self.tmp / "brief.json").write_text(json.dumps(self.brief), encoding="utf-8-sig")
        return self.cli("plan.py", "brief.json", "--budget", "192", "--rate", "24",
                        *args, **kwargs)

    def test_plan_and_last_title(self):
        self.brief["shots"][-1]["title"] = "Come aboard."
        plan = self.plan("--seconds", "64")
        self.assertIn("08 | 00:56 | 8s", plan)
        self.assertIn("Come aboard.\nTry loopway.example", plan)
        self.assertIn("No budget left", plan)

    def test_strict_runtime_and_shorter_closing(self):
        self.assertIn("runs 64s", self.plan("--seconds", "60", ok=False))
        self.brief["shots"][-1]["seconds"] = 4
        self.assertIn("Check speech timing", self.plan("--seconds", "60"))

    def test_reserve_and_invalid_length(self):
        self.assertIn("Over budget by 1", self.plan("--reserve", "1", ok=False))
        self.brief["seconds"] = False
        self.assertIn("positive whole seconds", self.plan(ok=False))

    def test_outdated_email_even_when_correct_block_is_present(self):
        copy = self.tmp / "share.txt"
        closing = "\n".join(self.brief["cta"])
        copy.write_text(closing, encoding="utf8")
        self.plan("--share-copy", copy)
        copy.write_text("Old: hello@old.example\n" + closing, encoding="utf8")
        self.assertIn("outside the approved", self.plan("--share-copy", copy, ok=False))
        copy.write_text(closing.replace("studio.example", "typo.example"), encoding="utf8")
        self.assertIn("Missing exact closing", self.plan("--share-copy", copy, ok=False))

    def make_media(self, source):
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            self.skipTest("Install ffmpeg and ffprobe to run media checks")
        film = self.tmp / "test film.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i",
                        "testsrc2=size=160x90:rate=24:duration=3", "-f", "lavfi", "-i",
                        source, "-t", "3", "-c:v", "mpeg4", "-c:a", "aac", film], check=True)
        return film

    def test_reuse_and_transition(self):
        self.brief["shots"][0].update(reuse=True, handoff="Hold the original ticket")
        plan = self.plan("--seconds", "64", "--reserve", "24")
        self.assertIn("7 to generate | 168 credits", plan)
        self.assertIn("Exit: Hold the original ticket", plan)
        self.brief["shots"][0]["reuse"] = "false"
        self.assertIn("boolean reuse", self.plan(ok=False))

    def test_precise_joins_and_quiet_middle(self):
        film = self.make_media("sine=frequency=660:sample_rate=48000,"
                               "volume=enable='between(t,1,1.6)':volume=0")
        args = [film, "--seconds", "3", "--out", "qa"]
        self.assertIn("quiet interval", self.cli("review.py", *args,
                      "--max-silence", "0.35", ok=False))
        self.assertIn("increasing", self.cli("review.py", *args, "--cuts", "2,1", ok=False))
        result = self.cli("review.py", *args, "--cuts", "0.7,2.12", "--max-silence", "1")
        self.assertIn("row 2 | 2.12s", result)
        self.assertTrue((self.tmp / "qa/joins-001.jpg").is_file())

    def test_regular_join_pages(self):
        film = self.make_media("sine=frequency=330:sample_rate=48000")
        args = [film, "--seconds", "3", "--shot", "0.4", "--joins", "--out", "qa"]
        self.assertIn("joins-002 row 1", self.cli("review.py", *args))
        self.assertEqual(len(list((self.tmp / "qa").glob("joins-*.jpg"))), 2)

    def test_silent_audio_fails(self):
        film = self.make_media("anullsrc=r=48000:cl=stereo")
        self.assertIn("silent or extremely quiet",
                      self.cli("review.py", film, "--seconds", "3", "--out", "qa", ok=False))
        self.assertFalse((self.tmp / "qa").exists())

    def test_review_partial_row_and_existing_output(self):
        film = self.make_media("sine=frequency=660:sample_rate=48000")
        args = ["--shot", "2", "--closing", "1", "--out", "qa"]
        self.assertIn("differs", self.cli("review.py", film, "--seconds", "7", *args, ok=False))
        result = self.cli("review.py", film, "--seconds", "3", *args)
        self.assertIn("LUFS", result)
        self.assertEqual(len(list((self.tmp / "qa").glob("closing-*.png"))), 3)
        self.assertTrue((self.tmp / "qa/motion-001.jpg").is_file())
        self.assertIn("preserve earlier checks",
                      self.cli("review.py", film, "--seconds", "3", *args, ok=False))
