#!/usr/bin/env python3
"""Extract and print content from persisted tool result files.
Usage: python3 extract-tool-result.py <file_path> [--offset N] [--limit N]
"""
import json
import sys
import argparse

parser = argparse.ArgumentParser(description="Extract tool result content")
parser.add_argument("file_path", help="Path to the tool result JSON file")
parser.add_argument("--offset", type=int, default=0, help="Character offset to start from")
parser.add_argument("--limit", type=int, default=8000, help="Max characters to print (0 for all)")
args = parser.parse_args()

with open(args.file_path) as f:
    data = json.load(f)

text = data.get("result", "")
if args.limit > 0:
    print(text[args.offset:args.offset + args.limit])
else:
    print(text[args.offset:])
