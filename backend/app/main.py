import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import agent_router, dashboard_router, gmail_router
from app.db.database import init_db
from app.services.scheduler import shutdown_scheduler, start_scheduler

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()           # cria as tabelas do SQLite no startup
    start_scheduler()   # inicia o polling a cada 5 minutos
    yield
    shutdown_scheduler()


app = FastAPI(title="Email Agent API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(gmail_router.router)
app.include_router(agent_router.router)
app.include_router(dashboard_router.router)

@app.get("/health")
def health():
    return {"status": "ok"}
