from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from core.workspace.manager import workspace_manager

router = APIRouter(prefix="/api/workspace", tags=["workspace"])


class OpenWorkspaceRequest(BaseModel):
    path: str


@router.post("/open")
async def open_workspace(request: OpenWorkspaceRequest):
    try:
        collection_name = workspace_manager.activate(request.path)
        return {
            "status": "success",
            "message": f"Workspace activated: {request.path}",
            "collection_name": collection_name,
            "state": workspace_manager.get_state(),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/state")
async def get_workspace_state():
    return workspace_manager.get_state()


@router.post("/scan")
async def scan_workspace():
    if not workspace_manager.active_workspace:
        raise HTTPException(status_code=400, detail="No active workspace. Open a project first.")
        
    from core.workspace.scanner import project_scanner
    from core.workspace.selector import file_selector
    
    # 1. Scan
    discovered_files = project_scanner.scan(workspace_manager.active_workspace)
    
    # 2. Select
    selected_files = file_selector.filter(discovered_files)
    
    return {
        "active_workspace": workspace_manager.active_workspace,
        "total_discovered": len(discovered_files),
        "total_selected_for_indexing": len(selected_files),
        "sample_files": selected_files[:5]  # Return first 5 to verify
    }
    
    
@router.post("/index")
async def index_workspace():
    from core.workspace.ingestor import project_ingestor
    if not workspace_manager.active_workspace:
        raise HTTPException(status_code=400, detail="No active workspace. Open a project first.")
        
    try:
        # Run indexing in the background
        import asyncio
        asyncio.create_task(project_ingestor.index_project())
        return {"status": "success", "message": "Indexing started in background."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))