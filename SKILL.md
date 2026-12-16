---
name: flow-explainer
description: Create or revise a single narrated product explainer in Google Flow using branded keyframes, motion graphics, music and Scenebuilder. Use for Flow product ads, short generated clips that need one coherent story, Flow page controls, creative direction, localized voiceovers, transition fixes and export checks.
---

# Flow Explainer

Deliver one playable film by default. Honor the requested language, duration, format, tool restrictions and budget. If the user asks for a script or plan first, stop at that stage.

## 1. Ground the story

- Read applicable project guidance, brand kit and feature evidence. Find one real customer decision, the tool that enables it, the required permission and the response that proves success. Use fictional records. Flag when a demonstration illustrates a configured workflow.
- Collect the exact product URL, company website, demo email, credit line and any required localizations from the current owner brief. Give the product the primary call to action. Resolve conflicting spellings before a paid render. Check older templates for stale addresses.
- Compare three openings mentally. Pick a visible problem in the first two seconds. Let one object carry the question through the decision to the result, such as a ticket changing times only after confirmation. Name the product and its job early.
- For revisions, inspect the existing film and the requested frame. Preserve approved material. Keep an independent local backup and a shot order before editing. A hard link alone is not a backup.

Before designing shots, use [creative direction](references/direction.md#choose-a-concept) to choose the most convincing visual demonstration. Record a short, audience-facing rationale in the working brief. Keep the delivered film focused on the buyer.

## 2. Plan the edit and costs

Map each shot to one visual change, one short line of speech and one sound cue. Allow room for a response and a clean cut. For an eight-second clip with a sound cue, try 12–16 English words first. Reserve time for actual pauses, numbers and brand names. Time the actual recording. Vary the rhythm with dialogue, quick inserts and a held payoff.

Check the sum against the requested runtime. Eight 8-second clips run 64 seconds. For a strict minute use a supported shorter clip or trim a silent hold in the editor without cutting speech.

Group channels by a customer task. Distinguish messaging, live voice, permission-based callbacks and automated event calls. Explain each benefit. Avoid suggesting universal coverage, automatic shared history, or built-in support for tools requiring setup. Use real, permitted icon assets as references and compare the generated shapes. For many connectors, use two clean boards with one concrete example each.

Check current model, duration, aspect ratio, outputs, available credits and price in Flow. Track stills and retries too. Prefer one output per shot. Never assume a particular model is free. Stop before exceeding the approved spend. If spending scope is unclear, prepare the plan and resolve it before generation.

Adapt [the fictional brief](references/example.json) outside the skill. For an exact duration, pass `--seconds`. Use `--reserve` to set credits aside for stills or replacements. If share copy exists, include `--share-copy` to compare the closing lines and catch stray email addresses. Use the actual quote, limit and runtime in place of the example numbers.

```sh
python scripts/plan.py brief.json --rate 24 --budget 216 --reserve 24 --seconds 64 --share-copy share.txt
```

Review the [eight-second motion example](references/direction.md#time-one-eight-second-shot) before spending credits. Check that each still contains the object that moves, and each spoken benefit has a corresponding visual result. For a revision, keep approved shots in sequence with `"reuse": true`. They contribute time without another generation charge. Optionally give a shot a `"handoff"` describing the shared pose, sound or change at its exit. Review both sides of every changed shot.

## 3. Create in Google Flow

For page navigation, button meanings, reference pairing, prompt replacement and export, consult [Flow controls](references/flow-controls.md). Use the available authorized Flow interface. If unavailable, save a ready-to-run shot pack and clearly state what still needs rendering. Do not send private code, credentials or live records as references.

1. For shot design and wording see [the direction patterns](references/direction.md). Match one approved style frame. Start with legible stills, checking spelling at phone size. Use negative space and protect safe margins. Default to object-led motion when no actors are needed.
2. Set the start frame. For connected shots, use the preceding exit image as the new Start and a distinct destination as End. For a held card with exact lettering, pin the same approved image at both ends when supported. Confirm the two loaded thumbnails, model, duration and single output before submitting. Animate the supporting objects while locking text. Even pinned images can drift in the middle.
3. Direct narration, music and effects together. Keep one voice description and musical motif across shots. Change speaker intentionally for dialogue. Save the actual model and voice details if available. Respect Flow-only requests by using its native audio, assembly and export. Local analysis is separate from editing.
4. Track pending, completed and failed jobs by unique shot name. If a submission times out, check the library and download status before retrying. Investigate the cause and avoid duplicate charges. Replace only failed or inaccurate shots within the budget.
5. Assemble the scene in Scenebuilder. Verify the selected clip and insertion side. After every insert wait for the expected runtime and check thumbnails before selecting another anchor. When replacing a shot, verify the new clip before removing the superseded timeline instance. Preserve the source asset. Export the full scene.

For another language, establish whether the requested deliverable is a dub, subtitle track or fully localized picture. See [language and audio](references/direction.md#localize-a-finished-film) before spending on replacement visuals.

## 4. Verify the download

Run `python scripts/review.py film.mp4 --seconds 64 --shot 8 --closing 8 --out review` with real values. Use the actual closing card length. For unequal shots use the actual cut points for manual checks. For continuous sound use `--max-silence 0.35` to reject quiet intervals of that many seconds or longer at the detector threshold. Use `--joins` to make before/after sheets for regular cuts, or `--cuts 5.5,12,18` for explicit internal cut times. Pick settings that match the real edit. Inspect reported gaps, loudness and peaks. A technical pass cannot certify the story or text.

- Review muted at small size. Check the problem, brand, numbers, icons, order of approvals, outcome and last card. Inspect intermediate frames at full size if an icon moves. Compare the printed and spoken URLs, company name, demo address and share copy character by character against the brief.
- Listen through each cut. Catch clipped words, unexpected voice changes, volume jumps and music drowning out speech. Review the downloaded file again after fixes.
- To confirm an account edit, reopen the saved scene and compare its title, length and closing shot with the download. Check the intended account and project before editing. A generated clip in the library is only an ingredient until it appears in the saved timeline.
- Deliver the verified master, editable scene link when available, duration, format and concise notes on any remaining limitations or illustrative assumptions. Save script and share copy beside the project. Keep private project assets out of public repositories. Posting a film is a separate action.
