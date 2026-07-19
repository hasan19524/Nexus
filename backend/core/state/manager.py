import json
import os


class StateManager:
    """Reusable system state abstraction. Persists state across restarts."""

    def __init__(self, file_path="nexus_state.json"):
        self.file_path = file_path
        self.state = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save(self):
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=4)

    def get(self, key: str, default=None):
        return self.state.get(key, default)

    def set(self, key: str, value):
        self.state[key] = value
        self._save()


state_manager = StateManager()
