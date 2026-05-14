from fastapi import FastAPI
from app.routes.expense_routes import router

app = FastAPI(title="AI Expense Extractor API")

# Register routes
app.include_router(router)