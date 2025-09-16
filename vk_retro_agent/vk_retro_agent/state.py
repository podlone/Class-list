from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict
from typing import Dict, Set


@dataclass
class StateData:
    seen_ids: Set[str]


class JsonStateStore:
    def __init__(self, path: str) -> None:
        self.path = path
        # Ensure directory exists
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

    def load(self) -> StateData:
        if not os.path.exists(self.path):
            return StateData(seen_ids=set())
        with open(self.path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        seen_ids = set(raw.get("seen_ids", []))
        return StateData(seen_ids=seen_ids)

    def save(self, state: StateData) -> None:
        serializable = {"seen_ids": sorted(list(state.seen_ids))}
        temp_path = self.path + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(serializable, f, ensure_ascii=False, indent=2)
        os.replace(temp_path, self.path)

