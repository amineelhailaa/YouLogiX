

class BaseError(Exception):
    def __init__(self, message : str) -> None:
        super().__init__(message)
        self.message = message



class NotFoundError(BaseError):
    pass

class ConflictError(BaseError):
    pass

class BusinessRuleError(BaseError):
    pass

class PermissionDeniedError(BaseError):
    pass

class UnauthorizedError(BaseError):
    pass