from fastapi import FastAPI
from app.routes.expense_routes import router

app = FastAPI()

app.include_router(router)

@app.get("/")
def home():
    return {
        "message": "AI Invoice Extraction API Running"
    }