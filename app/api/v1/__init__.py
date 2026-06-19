from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.role_1 import router as role_1_router
from app.api.v1.role_2 import router as role_2_router

router = APIRouter(prefix="/v1")

router.include_router(auth_router)
router.include_router(role_1_router)
router.include_router(role_2_router)
