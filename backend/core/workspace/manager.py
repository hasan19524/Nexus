import os
from core.state.manager import state_manager


class WorkspaceManager:
    """Manages the active workspace. Only one project can be active."""

    def __init__(self):
        self.active_workspace = state_manager.get("active_workspace_path")
        self.index_status = state_manager.get("index_status", "NOT_INDEXED")
        
        # State Reconciliation: If we restart while INDEXING or SCANNING, 
        # the background thread is dead. Force to OUTDATED.
        if self.index_status in ["SCANNING", "INDEXING"]:
            self.index_status = "OUTDATED"
            state_manager.set("index_status", self.index_status)

    def activate(self, path: str) -> str:
        """Activates a new workspace, deactivating any previous one."""
        if not os.path.isdir(path):
            raise ValueError(f"Directory does not exist: {path}")

        abs_path = os.path.abspath(path)
        project_name = os.path.basename(abs_path)

        self.active_workspace = abs_path
        self.index_status = "NOT_INDEXED"  # Reset status for new workspace

        state_manager.set("active_workspace_path", self.active_workspace)
        state_manager.set("index_status", self.index_status)

        return f"project_{project_name.lower()}"

    def get_active_collection_name(self) -> str | None:
        if not self.active_workspace:
            return None
        project_name = os.path.basename(self.active_workspace)
        return f"project_{project_name.lower()}"

    def set_index_status(self, status: str):
        """Updates the indexing lifecycle state."""
        valid_states = ["NOT_INDEXED", "SCANNING", "INDEXING", "READY", "OUTDATED"]
        if status not in valid_states:
            raise ValueError(f"Invalid index status: {status}")
        self.index_status = status
        state_manager.set("index_status", status)

    def get_state(self) -> dict:
        return {
            "active_workspace": self.active_workspace,
            "index_status": self.index_status,
        }


workspace_manager = WorkspaceManager()
