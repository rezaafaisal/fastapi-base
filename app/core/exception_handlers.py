import logging
from fastapi import Request, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import CustomException
from app.schemas.response import ErrorResponse

logger = logging.getLogger(__name__)

_VALIDATION_MESSAGES = {
    "missing": "Kolom {field} tidak boleh kosong.",
    "string_type": "Kolom {field} harus berupa teks.",
    "string_too_short": "Kolom {field} terlalu pendek.",
    "string_too_long": "Kolom {field} terlalu panjang.",
    "int_type": "Kolom {field} harus berupa angka bulat.",
    "int_parsing": "Kolom {field} harus berupa angka bulat.",
    "float_type": "Kolom {field} harus berupa angka.",
    "float_parsing": "Kolom {field} harus berupa angka.",
    "bool_type": "Kolom {field} harus berupa true atau false.",
    "enum": "Kolom {field} tidak valid.",
    "value_error": "Kolom {field} tidak valid.",
    "list_type": "Kolom {field} harus berupa daftar.",
    "too_short": "Kolom {field} minimal harus memiliki {min_length} item.",
    "too_long": "Kolom {field} maksimal {max_length} item.",
    "greater_than_equal": "Kolom {field} minimal {ge}.",
    "less_than_equal": "Kolom {field} maksimal {le}.",
    "greater_than": "Kolom {field} harus lebih dari {gt}.",
    "less_than": "Kolom {field} harus kurang dari {lt}.",
    "datetime_type": "Kolom {field} harus berupa tanggal/waktu yang valid.",
    "datetime_parsing": "Kolom {field} format tanggal/waktu tidak valid.",
    "date_type": "Kolom {field} harus berupa tanggal yang valid.",
    "date_parsing": "Kolom {field} format tanggal tidak valid.",
}


def _format_validation_message(error: dict) -> str:
    error_type = error.get("type", "")
    loc = error.get("loc", [])
    field = loc[-1] if loc else ""
    ctx = error.get("ctx", {})
    template = _VALIDATION_MESSAGES.get(error_type)
    if template:
        return template.format(field=field, **ctx)
    return error.get("msg", "Validation failed")


async def custom_exception_handler(request: Request, exc: CustomException):
    if exc.status_code >= 500:
        logger.exception(f"{exc.status_code} | {exc.message} | path={request.url.path}")
    else:
        logger.warning(f"{exc.status_code} | {exc.message} | path={request.url.path}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            code=exc.status_code,
            message=exc.message,
            details=exc.details,
        ).model_dump(),
    )


async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            code=exc.status_code,
            message=str(exc.detail),
            details=None,
        ).model_dump(),
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    cleaned_errors = [
        {k: v for k, v in error.items() if k != "ctx"}
        for error in errors
    ]
    message = _format_validation_message(errors[0]) if errors else "Validation failed"
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ErrorResponse(
            code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message=message,
            details=cleaned_errors,
        ).model_dump(),
    )


async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception(f"UnhandledException | path={request.url.path}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Unexpected server error",
            details=None,
        ).model_dump(),
    )


def register_exception_handlers(app) -> None:
    app.add_exception_handler(CustomException, custom_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
