from fastapi import FastAPI

app = FastAPI(
    title="Intelligent Adaptive Algorithmic Trading Engine",
    description="An AI-powered algorithmic trading and market intelligence platform.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Intelligent Trading Engine is running!",
        "status": "active",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Trading Engine"
    }