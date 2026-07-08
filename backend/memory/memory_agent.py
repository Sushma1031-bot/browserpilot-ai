"""
BrowserPilot AI - Memory Agent
Tracks recent tasks, frequently used searches, favorite websites, and the
last execution history so the Planner can personalize future plans.
"""
from collections import Counter
from typing import Any

from database import db

MAX_RECENT_TASKS = 20
MAX_FREQUENT_SEARCHES = 10


class MemoryAgent:
    def record_task(self, instruction: str, workflow: str, websites: list[str]) -> None:
        recent = db.memory_get("recent_tasks", [])
        recent.insert(0, {"instruction": instruction, "workflow": workflow})
        db.memory_set("recent_tasks", recent[:MAX_RECENT_TASKS])

        searches = db.memory_get("frequent_searches", {})
        searches[instruction.lower().strip()] = searches.get(instruction.lower().strip(), 0) + 1
        db.memory_set("frequent_searches", searches)

        favorites = db.memory_get("favorite_websites", {})
        for site in websites:
            favorites[site] = favorites.get(site, 0) + 1
        db.memory_set("favorite_websites", favorites)

    def get_recent_tasks(self) -> list[dict]:
        return db.memory_get("recent_tasks", [])

    def get_frequent_searches(self, top_n: int = MAX_FREQUENT_SEARCHES) -> list[dict]:
        searches = db.memory_get("frequent_searches", {})
        counted = Counter(searches)
        return [{"query": q, "count": c} for q, c in counted.most_common(top_n)]

    def get_favorite_websites(self, top_n: int = 10) -> list[dict]:
        favorites = db.memory_get("favorite_websites", {})
        counted = Counter(favorites)
        return [{"site": s, "count": c} for s, c in counted.most_common(top_n)]

    def snapshot(self) -> dict[str, Any]:
        """Full memory snapshot used by the dashboard's memory panel."""
        return {
            "recent_tasks": self.get_recent_tasks(),
            "frequent_searches": self.get_frequent_searches(),
            "favorite_websites": self.get_favorite_websites(),
        }


memory_agent = MemoryAgent()
