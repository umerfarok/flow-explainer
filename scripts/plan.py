"""Prepare Flow prompts from a brief. Local only. Python 3.10+."""
import argparse
import json
import math
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("brief", type=Path)
    p.add_argument("--rate", required=True, type=int, help="Quoted credits per video")
    p.add_argument("--budget", required=True, type=int, help="Credits allocated to video")
    args = p.parse_args()
    if min(args.rate, args.budget) < 0:
        p.error("Use nonnegative credit amounts")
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
        total, rows = 0, []
        for index, shot in enumerate(shots, 1):
            seconds = shot.get("seconds", data.get("seconds", 8))
            if type(seconds) is not int or seconds <= 0:
                raise ValueError("Use positive whole seconds")
            say, action = shot["say"].strip(), shot["motion"].strip()
            frame = shot["frame"].strip()
            if not frame or not action:
                raise ValueError(f"Missing frame or movement for shot {index}")
            title = shot["title"].strip()
            lines = card if index == len(shots) else ([title] if title else [])
            label = f"{index:02} | {total//60:02}:{total%60:02} | {seconds}s"
            if len(say.split()) > math.ceil(seconds * 2.65):
                label += " | Check speech timing"
            still = "Exact visible copy: " + " / ".join(lines) if lines else "No text."
            voice = f'Speak once: "{say}"' if say else "Instrumental only."
            rows.extend([label, f"Frame: {data['look']} {frame} {still}",
                         f"Motion: {action} Preserve artwork and text. {data['sound']} {voice}", ""])
            total += seconds
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
        p.error(f"Check the brief: {error}")
    cost = len(shots) * args.rate
    print(f"{data['product']} | {len(shots)} shots | {total}s | {cost} credits for video only")
    if cost > args.budget:
        p.error(f"Over budget by {cost - args.budget} credits. Revise the shot list.")
    if cost == args.budget and cost:
        print("No budget left for retries or paid stills.")
    print(*rows, sep="\n")


if __name__ == "__main__":
    main()
