from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import auth, users, tasks

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## Task Management REST API

A production-grade API with:
- **JWT Authentication** (access + refresh token rotation)
- **Role-Based Access Control** (admin / user)
- **Full CRUD** for tasks with soft delete and pagination
- **Swagger UI** at `/docs` | **ReDoc** at `/redoc`
    """,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS: custom middleware so headers are added to ALL responses (including 500s) ──
@app.middleware("http")
async def add_cors(request: Request, call_next):
    # Handle pre-flight immediately
    if request.method == "OPTIONS":
        from starlette.responses import Response
        response = Response(status_code=200)
    else:
        try:
            response = await call_next(request)
        except Exception as exc:
            response = JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"},
            )

    origin = request.headers.get("origin", "*")
    response.headers["Access-Control-Allow-Origin"]  = origin
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
    response.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type, Accept"
    response.headers["Vary"] = "Origin"
    return response


# Routers
API_PREFIX = "/api/v1"
app.include_router(auth.router,  prefix=API_PREFIX)
app.include_router(users.router, prefix=API_PREFIX)
app.include_router(tasks.router, prefix=API_PREFIX)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.APP_VERSION}


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
