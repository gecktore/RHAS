# СААЖ — сервис автоматизированного заселения сотрудников

Сервис управления пятиэтажными жилыми домами, однократной генерации квартир и спальных мест по грейдам, поиска свободного жилья и заселения сотрудников (вручную и автоматически) с проверкой данных через внешний сервис `Platform`.

Правила соответствия грейдов, этажей и вместимости квартир:

* `ms` — 1–2 этажи, 8 мест;
* `c` — 2–3 этажи, 4 места;
* `vs` — 4 этаж, 2 места;
* `gs` — 5 этаж, 1 место.

Номера квартир присваиваются сквозным порядком в пределах дома начиная с `1`. Заселение доступно только сотрудникам (`is_student = false`) с указанным грейдом; один сотрудник может занимать не более одного места.

## ER-диаграмма базы данных

```mermaid
erDiagram
    BUILDINGS ||--o{ APARTMENTS : "contains (ON DELETE CASCADE)"
    APARTMENTS ||--|{ BEDS : "has (ON DELETE CASCADE)"

    BUILDINGS {
        UUID id PK
        VARCHAR(255) name "NOT NULL"
        VARCHAR(500) address "NOT NULL"
        INTEGER floors_count "NOT NULL, DEFAULT 5, CHECK = 5"
    }

    APARTMENTS {
        UUID id PK
        UUID building_id FK "NOT NULL, IX, UQ(building_id, number)"
        VARCHAR(32) number "NOT NULL, UQ(building_id, number)"
        INTEGER floor "NOT NULL, CHECK 1..5"
        VARCHAR(10) grade "NOT NULL, ms | c | vs | gs"
        INTEGER capacity "NOT NULL, ms=8(1-2), c=4(2-3), vs=2(4), gs=1(5)"
    }

    BEDS {
        UUID id PK
        UUID apartment_id FK "NOT NULL, IX, UQ(apartment_id, number)"
        INTEGER number "NOT NULL, CHECK > 0, UQ(apartment_id, number)"
        UUID employee_uuid UK "NULL, UNIQUE (внешний UUID из Platform)"
        DATETIME occupied_at "NULL, UTC naive; NULL вместе с employee_uuid"
    }
```

## UML Activity: генерация квартир и мест

```mermaid
flowchart TD
    Start([Запрос POST /buildings/id/apartments/generate]) --> Parse[Pydantic: валидация FloorGradeConfigIn]
    Parse -->|Ошибка схемы| E422[422 Unprocessable Entity]
    Parse -->|OK| BeginTx[UnitOfWork: открыть транзакцию]
    BeginTx --> LockBuilding[buildings.get_for_update]
    LockBuilding --> Exists{Дом найден?}
    Exists -->|Нет| R404[Откат транзакции -> 404 BUILDING_NOT_FOUND]
    Exists -->|Да| HasApts{buildings.has_apartments?}
    HasApts -->|Да| R409[Откат транзакции -> 409 APARTMENTS_ALREADY_GENERATED]
    HasApts -->|Нет| ValidateCfg[ApartmentGenerator: не пусто, count > 0, этаж по грейду, нет дублей floor+grade]
    ValidateCfg -->|Нарушено| R400[Откат транзакции -> 400 INVALID_GENERATION_CONFIG]
    ValidateCfg -->|OK| BuildEntities[Сортировка по floor, grade; сквозные номера с 1; создание Apartment и capacity Bed]
    BuildEntities --> SaveAll[apartments.add_many + beds.add_many]
    SaveAll --> Commit[tx.commit]
    Commit --> Done([201 Created: GenerationOut])
```

## UML Sequence: ручное заселение

```mermaid
sequenceDiagram
    autonumber
    actor Client as Клиент
    participant API as FastAPI (assignments.py)
    participant UC as AssignManuallyUseCase
    participant Platform as PlatformClient
    participant UoW as UnitOfWork / БД
    participant Policy as AssigmentPolicy

    Client->>API: POST /api/v1/assignments/manual {employee_uuid, bed_id}
    API->>UC: execute(employee_uuid, bed_id)
    UC->>Platform: get_user(employee_uuid) [GET /users/{uuid}, X-API-KEY]
    alt Сбой сети / 401
        Platform-->>UC: ExternalServiceError
        UC-->>Client: 502 EXTERNAL_SERVICE_ERROR
    else Пользователь не найден
        Platform-->>UC: EmployeeNotFoundError
        UC-->>Client: 404 EMPLOYEE_NOT_FOUND
    end
    Platform-->>UC: User

    UC->>UoW: __aenter__() (начало транзакции)
    UC->>UoW: beds.get_for_update(bed_id)
    alt Место не найдено
        UoW-->>UC: None
        UC-->>Client: 404 BED_NOT_FOUND
    end
    UoW-->>UC: Bed
    UC->>UoW: apartments.get(bed.apartment_id)
    UoW-->>UC: Apartment

    UC->>Policy: validate(user, apartment, bed)
    alt Студент / неверный грейд, этаж или вместимость
        Policy-->>UC: StudentPermissiontError / GradeMismatchError
        UC-->>Client: 400 ValidationError
    else Место уже занято
        Policy-->>UC: BedAlreadyOccupiedError
        UC-->>Client: 409 BED_ALREADY_OCCUPIED
    end

    UC->>UoW: beds.is_employee_assigned(user.id)
    alt Сотрудник уже живёт на другом месте
        UoW-->>UC: True
        UC-->>Client: 409 EMPLOYEE_ALREADY_ASSIGNED
    end

    UC->>UoW: beds.save(assigned Bed с occupied_at UTC)
    UC->>UoW: commit()
    UoW-->>UC: OK
    UC-->>API: Bed
    API-->>Client: 201 Created (BedOut)
```

## UML Sequence: автоматическое заселение

```mermaid
sequenceDiagram
    autonumber
    actor Client as Клиент
    participant API as FastAPI (assignments.py)
    participant AutoUC as AssignAutomaticallyUseCase
    participant Platform as PlatformClient
    participant SearchUC as SearchAvailableApartmentUseCase
    participant UoW as UnitOfWork / БД
    participant Policy as AssigmentPolicy

    Client->>API: POST /api/v1/assignments/auto {employee_uuid, building_id?}
    API->>AutoUC: execute(employee_uuid, building_id)
    AutoUC->>Platform: get_user(employee_uuid)
    Platform-->>AutoUC: User
    AutoUC->>AutoUC: Проверка: not is_student и grade is not None

    loop Постраничный подбор (page_size = 50)
        AutoUC->>SearchUC: execute(building_id, grade=user.grade, limit=50, offset)
        SearchUC->>UoW: apartments.search_available(...)
        UoW-->>SearchUC: (items, total)
        SearchUC-->>AutoUC: Page[AvailableApartmentItem]
        alt Нет свободных квартир
            AutoUC-->>Client: 409 NO_AVAILABLE_BEDS
        end

        AutoUC->>AutoUC: Сортировка: len(free_beds), floor, int(number), затем bed.number
        loop По свободным местам-кандидатам
            AutoUC->>UoW: __aenter__() + beds.get_for_update(free_bed.id)
            UoW-->>AutoUC: Bed
            AutoUC->>UoW: apartments.get(bed.apartment_id)
            UoW-->>AutoUC: Apartment
            AutoUC->>Policy: validate(user, apartment, bed)
            alt Место успели занять (BedAlreadyOccupiedError)
                Policy-->>AutoUC: BedAlreadyOccupiedError
                AutoUC->>UoW: __aexit__() -> переход к следующему месту
            else Место свободно
                AutoUC->>UoW: beds.is_employee_assigned(user.id)
                alt Уже заселён
                    UoW-->>AutoUC: True
                    AutoUC-->>Client: 409 EMPLOYEE_ALREADY_ASSIGNED
                end
                AutoUC->>UoW: beds.save(assigned Bed) + commit()
                UoW-->>AutoUC: OK
                AutoUC-->>API: Bed
                API-->>Client: 201 Created (BedOut)
            end
        end
    end
```
