"""Prepare Flow prompts from a brief. Local only. Python 3.10+."""
import argparse
import json
import math
from pathlib import Path
import re


def check_copy(card, path):
    """Check the closing block in a plain-text caption before generating video."""
    text = path.read_text(encoding="utf-8-sig")
    lines = {line.strip() for line in text.splitlines()}
    for line in card:
        if line.strip() not in lines:
            raise ValueError(f"Missing exact closing line in share copy: {line}")
    email = re.compile(r"[\w.+-]+@[\w.-]+\.\w+")
    approved = set(email.findall("\n".join(card)))
    if approved and set(email.findall(text)) - approved:
        raise ValueError("Share copy includes an email outside the approved closing block")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("brief", type=Path)
    p.add_argument("--rate", required=True, type=int, help="Quoted credits per video")
    p.add_argument("--budget", required=True, type=int, help="Approved credit limit")
    p.add_argument("--reserve", type=int, default=0, help="Credits set aside for stills or retries")
    p.add_argument("--seconds", type=int, help="Required total runtime in whole seconds")
    p.add_argument("--share-copy", type=Path, help="Plain text with the exact closing lines")
    args = p.parse_args()
    if min(args.rate, args.budget, args.reserve) < 0:
        p.error("Use nonnegative credit amounts")
    if args.seconds is not None and args.seconds <= 0:
        p.error("Use a positive target duration")
    try:
        data = json.loads(args.brief.read_text(encoding="utf-8-sig"))
        shots, card = data["shots"], data["cta"]
        if not isinstance(shots, list) or not shots:
            raise ValueError("Add at least one shot")
        if not isinstance(card, list) or not card:
            raise ValueError("Supply exact closing lines in cta")
        if any(not isinstance(x, str) or not x.strip() for x in
               [data["product"], data["look"], data["sound"], *card]):
            raise ValueError("Product, direction, sound and closing lines must be nonempty strings")
        if args.share_copy:
            check_copy(card, args.share_copy)
        total, fresh, rows = 0, 0, []
        for index, shot in enumerate(shots, 1):
            reuse = shot.get("reuse", False)
            handoff = shot.get("handoff", "")
            if type(reuse) is not bool or not isinstance(handoff, str):
                raise ValueError(f"Shot {index} needs a boolean reuse and text handoff")
            fresh += int(not reuse)
            seconds = shot.get("seconds", data.get("seconds", 8))
            if type(seconds) is not int or seconds <= 0:
                raise ValueError("Use positive whole seconds")
            say, action = shot["say"].strip(), shot["motion"].strip()
            frame = shot["frame"].strip()
            if not frame or not action:
                raise ValueError(f"Missing frame or movement for shot {index}")
            title = shot["title"].strip()
            lines = [title] if title else []
            if index == len(shots):
                lines.extend(line.strip() for line in card if line.strip() != title)
            label = f"{index:02} | {total//60:02}:{total%60:02} | {seconds}s"
            if reuse:
                label += " | Reuse approved asset"
            if len(say.split()) > math.ceil(seconds * 2.65):
                label += " | Check speech timing"
            still = "Exact visible lines:\n" + "\n".join(lines) if lines else "No text."
            voice = f'Speak once: "{say}"' if say else "Instrumental only."
            rows.extend([label, f"Frame: {data['look']} {frame} {still}",
                         f"Motion: {action} Preserve artwork and text. {data['sound']} {voice}", ""])
            if handoff.strip():
                rows.insert(-1, "Exit: " + handoff.strip())
            total += seconds
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
        p.error(f"Check the brief: {error}")
    cost = fresh * args.rate
    print(f"{data['product']} | {len(shots)} shots | {total}s | {fresh} to generate | {cost} credits for video only")
    if args.seconds is not None and total != args.seconds:
        p.error(f"Shot list runs {total}s, expected {args.seconds}s. Adjust the shot lengths.")
    remaining = args.budget - cost - args.reserve
    if remaining < 0:
        p.error(f"Over budget by {-remaining} credits including reserve. Revise the shot list.")
    print(f"Reserved credits: {args.reserve} | Unallocated: {remaining}")
    if cost == args.budget and cost:
        print("No budget left for retries or paid stills.")
    print(*rows, sep="\n")


if __name__ == "__main__":
    main()
