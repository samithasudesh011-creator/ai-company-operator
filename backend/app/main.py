from fastapi import FastAPI

from app.approvals import router as approvals_router
from app.growth import router as growth_router
from app.memory import router as memory_router
from app.metrics import router as metrics_router
from app.settings import router as settings_router
from app.shop import router as shop_router
from app.tickets import router as tickets_router

app = FastAPI(title="AI Company Operator")
app.include_router(shop_router)
app.include_router(metrics_router)
app.include_router(tickets_router)
app.include_router(approvals_router)
app.include_router(memory_router)
app.include_router(growth_router)
app.include_router(settings_router)


@app.get("/health")
def health():
    return {"status": "ok"}
