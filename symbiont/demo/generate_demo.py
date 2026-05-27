#!/usr/bin/env python3
"""Symbiont demo data generator — regenerates demo/data.json"""
import json
import os
from datetime import datetime

OUT = os.path.join(os.path.dirname(__file__), "data.json")

# Read current data.json to preserve content, just update timestamp
with open(OUT, "r", encoding="utf-8") as f:
    data = json.load(f)

data["generated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")

print(f"Updated {OUT}")
