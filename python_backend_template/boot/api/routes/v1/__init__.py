from fastapi import APIRouter
from python_backend_template.boot.api.routes.v1.user import router as user_router


router = APIRouter(tags=["user"], prefix="/v1")
router.include_router(user_router)
