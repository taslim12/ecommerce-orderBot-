"""FastAPI application (M19)."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from shopmind.api.routes import admin, content, orders, reviews
from shopmind.exceptions import ShopMindError, exception_to_http


def create_app() -> FastAPI:
    app = FastAPI(title="ShopMind AI", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(orders.router, prefix="/api/v1")
    app.include_router(reviews.router, prefix="/api/v1")
    app.include_router(content.router, prefix="/api/v1")
    app.include_router(admin.router, prefix="/api/v1")

    @app.exception_handler(ShopMindError)
    async def shopmind_error_handler(_request: Request, exc: ShopMindError) -> JSONResponse:
        status, body = exception_to_http(exc)
        return JSONResponse(status_code=status, content=body)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = exc.errors()
        code = "VALIDATION_ERROR"
        message = "Request validation failed"
        for error in errors:
            loc = error.get("loc", ())
            msg = str(error.get("msg", ""))
            err_type = str(error.get("type", ""))
            if "reviews" in loc:
                if "at least 1" in msg.lower() or err_type == "too_short":
                    code = "REVIEWS_EMPTY"
                    message = "At least one review is required"
                    break
                if "at most 50" in msg.lower() or err_type == "too_long":
                    code = "REVIEWS_LIMIT_EXCEEDED"
                    message = "Maximum 50 reviews per request"
                    break
            if "target" in msg.lower() or "target is required" in msg.lower():
                code = "TARGET_REQUIRED"
                message = "Target is required for this mode"
                break
        serializable_errors = [
            {
                "loc": list(e.get("loc", ())),
                "msg": str(e.get("msg", "")),
                "type": str(e.get("type", "")),
            }
            for e in errors
        ]
        return JSONResponse(
            status_code=422,
            content={"error": message, "code": code, "detail": serializable_errors},
        )

    @app.exception_handler(ValidationError)
    async def pydantic_validation_handler(_request: Request, exc: ValidationError) -> JSONResponse:
        code = "VALIDATION_ERROR"
        message = "Validation failed"
        for error in exc.errors():
            msg = str(error.get("msg", ""))
            loc = error.get("loc", ())
            if "reviews" in loc:
                if "at least 1" in msg.lower():
                    code = "REVIEWS_EMPTY"
                    message = "At least one review is required"
                elif "at most 50" in msg.lower():
                    code = "REVIEWS_LIMIT_EXCEEDED"
                    message = "Maximum 50 reviews per request"
            if "target is required" in msg.lower():
                code = "TARGET_REQUIRED"
                message = "Target is required for this mode"
        return JSONResponse(
            status_code=422,
            content={"error": message, "code": code, "detail": exc.errors()},
        )

    return app


app = create_app()
