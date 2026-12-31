import os

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.routers.employees import router
from app.services.employee_service import DatabaseError, EmptySearchError

load_dotenv()

app = FastAPI(title="Employee Directory API", version="1.0.0")

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(router)


@app.exception_handler(EmptySearchError)
async def empty_search_handler(request: Request, exc: EmptySearchError) -> JSONResponse:
    return JSONResponse(
        status_code=400,
        content={"detail": "Search query cannot be empty."},
    )


@app.exception_handler(DatabaseError)
async def database_error_handler(request: Request, exc: DatabaseError) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={"detail": "Could not reach the employee database. Please try again later."},
    )
