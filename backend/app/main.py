from fastapi import FastAPI

app = FastAPI(title="AI Company Operator")


@app.get("/health")
def health():
    return {"status": "ok"}
