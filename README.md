# Flow Explainer

A Codex skill for making a narrated product film in Google Flow. Start with one customer problem, show the decision that changes the outcome, and export a single film with a legible call to action.

## Install

Clone this repository into your Codex skills directory. With the default location, run the following in PowerShell, Bash or Zsh.

```sh
git clone https://github.com/umerfarok/flow-explainer.git "$HOME/.codex/skills/flow-explainer"
```

If you use a custom Codex home, use its skills directory instead. Start a new Codex session and try this prompt.

> Use $flow-explainer to make a 64-second motion graphics film for my booking product. Show one customer switching to an earlier time. Use the official brand kit, English narration, quiet music and no people on screen. Check my product guide for the exact signup address. Plan within my credit budget and verify the final MP4.

To change an existing film, supply the scene link or local video, the change you want, the verified closing copy and your spend limit. Ask for a storyboard only if you want to review it first.

## What runs where

Codex follows [the skill](SKILL.md) using your authorized Google Flow session and available browser controls. Generation and editing require access to Flow. Check the quoted cost in your account. The optional Python utilities run locally without account access. They never submit a job or publish a video.

### Make a shot list

With Python 3.10 or newer, run this from the repository root. On systems that use `python3`, substitute that command.

```sh
python scripts/plan.py references/example.json --rate 24 --budget 192
```

The [fictional example](references/example.json) produces eight timed shots, frame direction, narration, and motion prompts. Copy it into your own project and change the brief. The planner uses the supplied per-video quote, one output per shot. Budget separately for any paid image generation, additional outputs or retries. The example numbers are illustrative.

### Check a download

Install FFmpeg and FFprobe. Supply the expected length of the finished film, a sampling interval and a fresh output folder.

```sh
python scripts/review.py film.mp4 --seconds 64 --shot 8 --out review
```

The checker verifies stream presence and duration, decodes the file, and writes motion contact sheets plus three full-size frames from the last interval. It prints a SHA-256 checksum for comparing copies. Inspect the frames for invented text, changed icons and contact details. Listen for missing words and abrupt cuts. These creative checks need a reviewer.

Keep real briefs, client assets and exports outside this public repository. The included sample uses fictional details and reserved example domains.
