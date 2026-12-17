from fastapi import FastAPI
from app.core import models  # noqa: F401  (loads every table, so foreign keys can be resolved)
from app.core.handlers import register_handlers
app = FastAPI(title="YouLogiX")
register_handlers(app)

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
