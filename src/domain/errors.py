class DomainError(Exception):
    code: str = "DOMAIN_ERROR"
    default_message: str = "Ошибка предметной области"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)

class ValidationError(DomainError): 
    code = "VALIDATION_ERROR" 
    default_message = "Ошибка валидации"

class NotFoundError(DomainError):
    code = "NOT_FOUND_ERROR"
    default_message = "Объект не найден"

class ConflictError(DomainError):
    code = "CONFLICT_ERROR"
    default_message = "Конфликт состояния"

class BuildingNotFoundError(NotFoundError):
    code = "BUILDING_NOT_FOUND"
    default_message = "Дом не найден"

class BedNotFoundError(NotFoundError):
    code = "BED_NOT_FOUND"
    default_message = "Место не найден"

class EmployeeNotFoundError(NotFoundError):
    code = "EMPLOYEE_NOT_FOUND"
    default_message = "Сотрудник не найден во внешнем сервисе Platform"

class BuildingHasResidentsError(ConflictError):
    code = "BUILDING_HAS_RESIDENTS"
    default_message = "Нельзя удалить дом, в котором есть заселенные сотрудники"

class ApartmentsAlreadyGeneratedError(ConflictError):
    code = "APARTMENTS_ALREADY_GENERATED"
    default_message = "Квартиры для этого дома уже сгенерированы"

class BedAlreadyOccupiedError(ConflictError):
    code = "BED_ALREADY_OCCUPIED"
    default_message = "Выбранное место уже занято"

class EmployeeAlreadyAssignedError(ConflictError):
    code = "EMPLOYEE_ALREADY_ASSIGNED"
    default_message = "Сотрудник уже занимает другое место"

class NoAvailableBedsError(ConflictError):
    code = "NO_AVAILABLE_BEDS"
    default_message = "Нет доступных мест для заселения"

class StudentPermissiontError(ValidationError):
    code = "STUDENT_PERMISSION_FORBIDDEN"
    default_message = "Заселение доступно только для сотрудников"

class GradeMismatchError(ValidationError):
    code = "GRADE_MISMATCH"
    default_message = "Параметры квартиры не соотвутсвуют грейду сотрудника"

class InvalidGenerationCongfigError(ValidationError):
    code = "INVALID_GENERATION_CONFIG"
    default_message = "Неккоректная конфигурация генерации квартир"

class ExternalServiceError(DomainError):
    code = "EXTERNAL_SERVICE_ERROR"
    default_message = "Ошибка обращения к внешнему сервису Platform"
