from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database.connection import init_db
from routers import chat, conversations, workspace
from core.tools.registry import tool_registry
from core.retrieval.vector_db import vector_db  # Import to initialize on startup


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    tool_registry.discover_capabilities()
    # ChromaDB initializes on import, but we print it here for logging continuity
    print("[Nexus Kernel] Vector DB ready.")
    yield


app = FastAPI(title="Nexus v0.5 Backend", version="0.5.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(conversations.router)
app.include_router(workspace.router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "version": "0.5.0"}
