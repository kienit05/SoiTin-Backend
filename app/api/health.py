from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
def health_live() -> dict[str, str]:
    """Kiểm tra tiến trình API đang hoạt động."""
    return {"status": "ok"}


@router.get("/ready")
def health_ready() -> dict[str, str]:
    """Kiểm tra trạng thái sẵn sàng của các thành phần hệ thống."""
    settings = get_settings()
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "mode": settings.app_mode,
        "database": "configured" if settings.database_url else "not_configured",
        "model": "not_loaded",
    }
