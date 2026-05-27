"""Symbiont · data.json schema definition

Field names + default structure. Users fill in actual data via generate.py.
"""

SCHEMA = {
    "generated_at": "",  # ISO timestamp
    "entities": [],      # [{"name": str, "type": str, "location": str, "analogy": str}]
    "pillars": [],       # [{"name": str, "role": str, "key": str}]
    "protocols": {
        "count": 0,
        "items": [],     # [{"num": int, "title": str, "summary": str}]
        "soul_pact": [],  # [{"title": str, "body": str}]
    },
    "quality_score": [], # [{"name": str, ...}]
    "skills": [],        # [{"name": str, "description": str}]
    "agents": [],        # [{"name": str, "description": str, "model": str}]
    "recent_commits": [],  # [{"hash": str, "subject": str, "rel": str}]
    "latest_inspection": None,  # {"title": str, "conclusion": str, "body_preview": str}
    "learning_topics": [],  # [{"name": str, "title": str}]
    "cron": [],          # [{"comment": str, "cmd": str}]
}
