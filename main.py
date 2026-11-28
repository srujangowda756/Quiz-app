from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.question import question


app = FastAPI(
    title="Quiz app",
    description="the quiz app you need",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/health")
async def health_route():
    return {
        "status": "working",
        "service": "scheduler"
    }


app.include_router(question)