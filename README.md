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

## Make the animation explain the product

Start with a customer decision. Keep a single prop in view, time its movement to the spoken line, and let the result appear only after the product succeeds. Watch the edit muted, then listen through each cut. The [animation guide](references/direction.md) includes an eight-second timing example, prompt patterns and fixes for slow pacing, shifting logos and clipped speech.

The [Flow controls guide](references/flow-controls.md) walks through the project library, keyframes, prompt replacement, clip insertion and scene download. The [creative direction guide](references/direction.md#choose-a-concept) covers concept selection, shot transitions and language versions.

## What runs where

Codex follows [the skill](SKILL.md) using your authorized Google Flow session and available browser controls. Generation and editing require access to Flow. Check the quoted cost in your account. The optional Python utilities run locally without account access. They never submit a job or publish a video.

### Make a shot list

With Python 3.10 or newer, run this from the repository root. On systems that use `python3`, substitute that command.

```sh
python scripts/plan.py references/example.json --rate 24 --budget 216 --reserve 24 --seconds 64
```

The [fictional example](references/example.json) produces eight timed shots, frame direction, narration, and motion prompts. Copy it into your own project and change the brief. The planner uses the supplied per-video quote, one output per shot. Budget separately for any paid image generation, additional outputs or retries. The example numbers are illustrative.

Use `"reuse": true` on an approved shot to include its duration without paying to generate it again. A text `handoff` field records the exit motion for the next shot. Set `seconds` on an individual shot to override the default length. With `--seconds`, an incorrect total stops the plan. The planner subtracts `--reserve` from the usable budget. Use one quote per run and account for different prices separately.

Add `--share-copy share.txt` to check a plain-text caption. Put each approved closing line from `cta` on its own line in the caption. The checker ignores outer whitespace, flags missing lines, and rejects additional email addresses when the approved block contains an email. It cannot read text inside a video.

### Check a download

Install FFmpeg and FFprobe. Supply the expected length of the finished film, a sampling interval and a fresh output folder.

```sh
python scripts/review.py film.mp4 --seconds 64 --shot 8 --closing 8 --out review
```

The checker verifies streams and duration, decodes the file, and writes motion contact sheets plus three full-size frames from the closing interval. Set `--closing` to the actual end card duration. It reports integrated loudness, true peak, quiet intervals and a SHA-256 checksum. It rejects silent tracks or tracks peaking at or below −50 dBFS. Music alone can pass, so listen for narration and check the spelling, logos and picture manually.

Add `--joins` for frame pairs across regular cuts or `--cuts 6,13.5,21` for selected timestamps. Read each sheet left to right, one boundary per row. Add `--max-silence 0.35` to fail on 350 ms or more below −50 dB, including the opening and closing. Choose the limit to allow intentional pauses.

Run `python -B -m unittest discover -s tests -v` to exercise the utilities on the sample brief and temporary synthetic media. Media checks require FFmpeg and FFprobe. No Flow credits are used by the tests.

Keep real briefs, client assets and exports outside this public repository. The included sample uses fictional details and reserved example domains.
