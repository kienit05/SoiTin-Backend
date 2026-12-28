from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.health import router as health_router
from app.api.routes import router as api_router
from app.core.config import get_settings
from app.services.verification import InvalidInput


def create_app() -> FastAPI:
    """Khởi tạo ứng dụng FastAPI cho SoiTin Backend API."""
    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Backend API cho hệ thống hỗ trợ kiểm chứng thông tin tiếng Việt SoiTin.",
    )

    if settings.cors_origin_list:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origin_list,
            allow_credentials=False,
            allow_methods=["GET", "POST"],
            allow_headers=["Content-Type"],
        )

    @application.exception_handler(InvalidInput)
    async def invalid_input_handler(_request: Request, exc: InvalidInput) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, _exc: Exception) -> JSONResponse:
        # Không trả stack trace cho client theo yêu cầu phi chức năng.
        return JSONResponse(
            status_code=500,
            content={
                "error": "SYSTEM_ERROR",
                "message": "Đã xảy ra lỗi hệ thống. Vui lòng thử lại sau.",
            },
        )

    application.include_router(health_router)
    application.include_router(api_router)

    @application.get("/", tags=["meta"])
    def root() -> dict[str, str]:
        """Thông tin cơ bản về SoiTin Backend API."""
        return {
            "app": settings.app_name,
            "version": settings.app_version,
            "mode": settings.app_mode,
            "docs": "/docs",
            "health": "/health/live",
        }

    return application


app = create_app()
