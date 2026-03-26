#!/usr/bin/env python3
"""Parse calendar events from a persisted tool result JSON file.
Usage: python3 parse-calendar-events.py <file_path> [--detailed] [--limit N]

Prints event titles and start times in a compact format.
With --detailed, includes attendees and descriptions.
"""
import json
import sys
import argparse

parser = argparse.ArgumentParser(description="Parse calendar events from tool result JSON")
parser.add_argument("file_path", help="Path to the tool result JSON file")
parser.add_argument("--detailed", action="store_true", help="Include attendees and descriptions")
parser.add_argument("--limit", type=int, default=100, help="Max events to print")
args = parser.parse_args()

with open(args.file_path) as f:
    data = json.load(f)

text = data.get("result", "")

# Split by event entries (each starts with '- "')
events = text.split('- "')
count = 0
for e in events[1:]:
    if count >= args.limit:
        break
    lines = e.strip().split("\n")
    # Title is the first line up to the closing quote
    title = lines[0].split('"')[0] if lines else "Unknown"

    start = ""
    end = ""
    attendees = []
    description_lines = []

    for line in lines:
        stripped = line.strip()
        if "Starts:" in stripped:
            start = stripped
        elif "Ends:" in stripped:
            end = stripped
        elif stripped.startswith("- ") and "@" in stripped and args.detailed:
            attendees.append(stripped[2:])
        elif stripped.startswith("Description:") and args.detailed:
            description_lines.append(stripped)

    count += 1
    print(f"{count}. {title} | {start}")
    if args.detailed:
        if end:
            print(f"   {end}")
        if attendees:
            print(f"   Attendees: {', '.join(attendees[:5])}")
            if len(attendees) > 5:
                print(f"   ... and {len(attendees) - 5} more")
        if description_lines:
            for dl in description_lines[:2]:
                print(f"   {dl[:200]}")
    print()
