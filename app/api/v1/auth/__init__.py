from fastapi import APIRouter

from .login import router as login_router
from .register import router as register_router
from .refresh import router as refresh_router
from .check import router as check_router
from .verify_email import router as verify_email_router

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

router.include_router(login_router)
router.include_router(register_router)
router.include_router(refresh_router)
router.include_router(check_router)
router.include_router(verify_email_router)
