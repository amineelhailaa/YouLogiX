from fastapi import FastAPI
from app.core import models  # noqa: F401  (loads every table, so foreign keys can be resolved)
from app.core.handlers import register_handlers
from app.modules.addresses.router import router as addresses_router
from app.modules.auth.router import router as auth_router
from app.modules.clients.router import router as clients_router
from app.modules.couriers.router import router as couriers_router
from app.modules.notifications.router import router as notifications_router
from app.modules.parcels.router import router as parcels_router
from app.modules.parcels.router import tracking_router
from app.modules.recipients.router import router as recipients_router
from app.modules.zones.router import router as zones_router
app = FastAPI(title="YouLogiX")
register_handlers(app)
app.include_router(auth_router)
app.include_router(clients_router)
app.include_router(couriers_router)
app.include_router(zones_router)
app.include_router(recipients_router)
app.include_router(addresses_router)
app.include_router(parcels_router)
app.include_router(tracking_router)
app.include_router(notifications_router)

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
