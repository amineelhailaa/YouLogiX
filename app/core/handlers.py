from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.core.exceptions import (
    BaseError,
    BusinessRuleError,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
    UnauthorizedError,
)

STATUS_CODE : dict[type[BaseError] , int] = {
    NotFoundError : 404,
    ConflictError : 409,
    BusinessRuleError : 422,
    PermissionDeniedError : 403,
    UnauthorizedError: 401
}


def handle_app_error(request: Request, exception : BaseError)-> JSONResponse :
    status_code = STATUS_CODE.get(type(exception), 400)
    headers = {"WWW-Authenticate": "Bearer"} if status_code == 401 else None
    return JSONResponse(
        status_code = status_code,
        content={
            "detail":exception.message
        },
        headers=headers
    )


def handle_validation_error(request: Request, exception: RequestValidationError)->JSONResponse:
    errors = [
        {
            "field": ".".join(str(part) for part in error["loc"]),
            "message": error["msg"]
        } for error in exception.errors()
    ]

    return JSONResponse(status_code=422, content={
        "detail": "invalid data",
        "errors": errors
    })


def handle_unexpected_error(request: Request, exception: Exception)-> JSONResponse:
    return JSONResponse(status_code=500, content={
        "detail": "Internal server error :( !"
    })




def register_handlers(app: FastAPI)-> None:
    app.add_exception_handler(BaseError, handle_app_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(Exception, handle_unexpected_error)