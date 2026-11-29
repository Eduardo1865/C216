import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.produtos import router as produtos_router
from app.routers.tags import router as tags_router

app = FastAPI(title="C216 Projeto Final")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origem.strip()
        for origem in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173",
        ).split(",")
        if origem.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(produtos_router)
app.include_router(tags_router)
