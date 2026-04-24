from fastapi import APIRouter
from python_backend_template.boot.api.routes.home import router as home_router
from python_backend_template.boot.api.routes.v1 import router as v1_router

router = APIRouter()
router.include_router(home_router)
router.include_router(v1_router)

__all__ = ["router"]
