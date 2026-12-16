from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.analytics import router as analytics_router
from app.api.rag import router as rag_router
from app.api.assistant import router as assistant_router

app = FastAPI(
    title="AI Data Assistant",
    description="An AI assistant combining RAG and SQL analytics",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analytics_router)
app.include_router(rag_router)
app.include_router(assistant_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to AI Data Assistant",
        "status": "running",
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "AI Data Assistant",
    }
