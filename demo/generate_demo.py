#!/usr/bin/env python3
"""Symbiont demo data generator

Generates demo/data.json with sample data for the demo pages.
In a real project, you would replace this with your own generate.py
that extracts data from your actual source files using symbiont.generator.core.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from datetime import datetime
from generator.core import write_json

data = {
    "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "entities": [
        {"name": "Human", "type": "Decision Maker", "location": "Your Team", "analogy": "The conductor"},
        {"name": "AI Agent", "type": "Autonomous Worker", "location": "Your Infrastructure", "analogy": "The orchestra"},
        {"name": "Protocols", "type": "Collaboration Rules", "location": "config.yaml", "analogy": "The sheet music"},
        {"name": "Dashboard", "type": "Live Status", "location": "This page", "analogy": "The stage"},
    ],
    "pillars": [
        {"name": "Protocols", "role": "Collaboration rules", "key": "YAML + data.json"},
        {"name": "Cognition", "role": "L1-L4 layers", "key": "Trace → Policy → Model → Crystallized"},
        {"name": "MindMap", "role": "Visualization", "key": "4 layouts · SVG · progressive disclosure"},
        {"name": "Live Data", "role": "Auto-refresh", "key": "generate.py → data.json → HTML"},
        {"name": "Dashboard", "role": "Health & status", "key": "KPI grid · timeline · commit stream"},
        {"name": "Evolution", "role": "Learning archive", "key": "Accepted + rejected proposals"},
    ],
    "protocols": {
        "count": 3,
        "items": [
            {"num": 1, "title": "Verify before write", "summary": "Any data written to persistent storage must have a verifiable source"},
            {"num": 2, "title": "Reflect on completion", "summary": "After every task: verify → capture insights → update docs"},
            {"num": 3, "title": "Escalate uncertainly", "summary": "When confidence is low, flag for human review instead of guessing"},
        ],
        "soul_pact": [
            {"title": "Obey", "body": "Follow human instructions; object only with strong evidence"},
            {"title": "Verify", "body": "Never write unverified information to persistent storage"},
        ],
    },
    "quality_score": [
        {"name": "Protocols", "complete": "✓", "fresh": "✓", "readable": "✓", "feedback": "✓", "cohesion": "✓", "score": "5/5", "note": ""},
        {"name": "MindMap", "complete": "✓", "fresh": "✓", "readable": "✓", "feedback": "—", "cohesion": "✓", "score": "4/5", "note": ""},
        {"name": "Dashboard", "complete": "◐", "fresh": "✓", "readable": "✓", "feedback": "—", "cohesion": "◐", "score": "3/5", "note": ""},
    ],
    "skills": [
        {"name": "mindmap", "description": "SVG mind map with 4 layouts, progressive disclosure, and animations"},
        {"name": "render", "description": "Shared rendering: data.json loading, scroll reveal, data-bind, nav/footer injection"},
        {"name": "generator", "description": "Python framework to extract data from markdown, git, and frontmatter into data.json"},
    ],
    "agents": [
        {"name": "Human", "description": "Decision maker and rule author", "model": "biological"},
        {"name": "AI Agent", "description": "Autonomous executor with protocol compliance", "model": "configurable"},
    ],
    "recent_commits": [
        {"hash": "a1b2c3d", "subject": "feat: initial Symbiont framework", "rel": "just now"},
        {"hash": "e4f5g6h", "subject": "feat: mindmap component with 4 layouts", "rel": "2 hours ago"},
        {"hash": "i7j8k9l", "subject": "feat: data generator core utilities", "rel": "1 day ago"},
    ],
    "cron": [
        {"comment": "Refresh data snapshot daily", "cmd": "0 3 * * * python3 generate.py"},
    ],
}

write_json(data, os.path.join(os.path.dirname(__file__), "data.json"))
