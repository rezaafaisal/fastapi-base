from contextlib import asynccontextmanager
from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup: initialize resources here
    yield
    # shutdown: clean up resources here
