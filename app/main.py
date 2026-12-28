from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from app.api.health import router as health_router
from app.api.routes import router as api_router
from app.core.config import get_settings

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


def create_app() -> FastAPI:
    """Khởi tạo ứng dụng FastAPI cho SoiTin."""
    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Hệ thống hỗ trợ kiểm chứng thông tin tiếng Việt bằng bằng chứng từ báo chí.",
    )

    if settings.cors_origin_list:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origin_list,
            allow_credentials=False,
            allow_methods=["GET", "POST"],
            allow_headers=["Content-Type"],
        )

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

    @application.get("/", include_in_schema=False)
    def home_page() -> FileResponse:
        return FileResponse(WEB_DIR / "index.html")

    @application.get("/check", include_in_schema=False)
    def check_page() -> FileResponse:
        return FileResponse(WEB_DIR / "check.html")

    return application


app = create_app()
