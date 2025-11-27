from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.database import Base, engine
from .routes import operators, sources, leads, contacts, stats

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield


app = FastAPI(
    title="Mini CRM Lead Distribution (Async)",
    lifespan=lifespan,
)

app.include_router(operators.router, tags=["operators"])
app.include_router(sources.router, tags=["sources"])
app.include_router(leads.router, tags=["leads"])
app.include_router(contacts.router, tags=["contacts"])
app.include_router(stats.router, tags=["stats"])
