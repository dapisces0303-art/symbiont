"""Symbiont · data.json schema definition

Mirrors the actual fields consumed by the demo pages
(demo/index.html · demo/cognition.html · demo/governance.html).

For a working sample, see `demo/data.json`. Your `generate.py` should
produce a JSON of the same shape — use helpers in `src/generator/core.py`
to extract git log / markdown frontmatter / directory listings.
"""

SCHEMA = {
    # ISO-like timestamp string, written by your generate.py
    "generated_at": "",

    # Used by index.html / governance.html hero
    "symbiosis": {
        "thesis": "",                 # one-liner that captures the project's claim
        "versus_harness": [],         # [{"dimension": str, "harness": str, "symbiont": str}]
    },

    # Used by index.html metabolism section
    "metabolism": {
        "steps": [],                  # [{"step": str, "icon": str, "color": str,
                                      #   "description": str, "example": str}]
    },

    # Used by cognition.html
    "cognition_layers": [],           # [{"layer": "L1|L2|L3|L4", "name": str,
                                      #   "subtitle": str, "color": str, "analogy": str,
                                      #   "description": str, "promote_rule": str,
                                      #   "examples": [...]}]

    # Used by governance.html (active_protocols drives the live simulator;
    # rejected_proposals renders as the lower cards)
    "governance": {
        "active_protocols": [],       # [{"id": int, "title": str, "status": str,
                                      #   "summary": str, "impact": str,
                                      #   "toggle_effect_off": str}]
        "rejected_proposals": [],     # [{"proposal": str, "rejected_by": str,
                                      #   "reason": str, "lesson": str}]
    },

    # Used by index.html footer / overview
    "pillars": [],                    # [{"name": str, "role": str, "color": str}]
}
