from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.core.exceptions import *

STATUS_CODE : dict[type[BaseError] , int] = {
    NoteFoundError : 404,
    ConflictError : 409,
    BusinessRuleError : 422,
    PermissionError: 403
}


def handle_app_error(request: Request, exception : BaseError)-> JSONResponse :
    status_code = STATUS_CODE.get(type(exception), 400)
    return JSONResponse(
        status_code = status_code,
        content={
            "success": False,
            "messsage":
        }
    )