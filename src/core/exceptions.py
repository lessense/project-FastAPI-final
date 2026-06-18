# src/core/exceptions.py

class AppException(Exception):
    """Базовое исключение приложения"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class DatabaseError(AppException):
    """Ошибка базы данных"""
    def __init__(self, message: str):
        super().__init__(f"Ошибка базы данных: {message}", status_code=500)


# Алиас для обратной совместимости
InfrastructureException = DatabaseError


class NotFoundError(AppException):
    """Объект не найден"""
    def __init__(self, entity: str, id: int = None, slug: str = None):
        if id:
            message = f"{entity} с ID {id} не найден"
        elif slug:
            message = f"{entity} с slug '{slug}' не найден"
        else:
            message = f"{entity} не найден"
        super().__init__(message, status_code=404)


# Алиас для обратной совместимости
NotFoundException = NotFoundError


class AlreadyExistsError(AppException):
    """Объект уже существует"""
    def __init__(self, entity: str, field: str = None, value: str = None):
        if field and value:
            message = f"{entity} с {field} '{value}' уже существует"
        else:
            message = f"{entity} уже существует"
        super().__init__(message, status_code=409)


# Алиас для обратной совместимости
AlreadyExistsException = AlreadyExistsError


class ValidationError(AppException):
    """Ошибка валидации"""
    def __init__(self, message: str):
        super().__init__(message, status_code=422)


class PermissionDeniedError(AppException):
    """Доступ запрещён"""
    def __init__(self, message: str = "Доступ запрещён"):
        super().__init__(message, status_code=403)