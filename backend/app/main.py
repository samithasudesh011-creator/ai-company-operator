from fastapi import FastAPI

from app.shop import router as shop_router

app = FastAPI(title="AI Company Operator")
app.include_router(shop_router)


@app.get("/health")
def health():
    return {"status": "ok"}
