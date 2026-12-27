# Arquitectura — ShopAPI (FastAPI edition)

Clean Architecture (Uncle Bob), cuatro anillos, regla de dependencia estricta:
el código solo puede importar hacia adentro.

┌─────────────────────────────────────────────────────────────┐
│ Frameworks & Drivers                                         │
│  app/infrastructure/   (SQLAlchemy, JWT, bcrypt, SMTP, FS)    │
│  app/presentation/     (FastAPI: routers, schemas, DI)        │
│        │ implementa / llama a                                 │
│        ▼                                                      │
│ ┌───────────────────────────────────────────────────────┐    │
│ │ Use Cases — app/application/use_cases/                  │    │
│ │   solo depende de interfaces (puertos) del dominio      │    │
│ │        │ depende de                                      │    │
│ │        ▼                                                  │    │
│ │ ┌───────────────────────────────────────────────────┐  │    │
│ │ │ Entities — app/domain/                              │  │    │
│ │ │   entities/   value_objects/   repositories/ (ABC)   │  │    │
│ │ │   services/ (ABC + funciones puras)  exceptions.py   │  │    │
│ │ │   NO importa nada de los anillos exteriores          │  │    │
│ │ └───────────────────────────────────────────────────┘  │    │
│ └───────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘

Verificable en una línea: `grep -rn "from app.infrastructure\|from app.presentation" app/domain/ app/application/`
no debe devolver nada.


## Mapa de carpetas → anillo

| Carpeta | Anillo | Contiene |
|---|---|---|
| `app/domain/entities/` | Entities | `User`, `Category`, `Product`, `Order`/`OrderItem`, `PasswordResetToken`, `BlacklistedToken` — dataclasses puras con sus reglas de negocio (`Product.price_with_tax`, `Order.recalculate_total()`) |
| `app/domain/repositories/` | Entities (puertos) | Interfaces `ABC` que los casos de uso necesitan de la persistencia |
| `app/domain/services/` | Entities (puertos + funciones puras) | `PasswordHasher`, `TokenService`, `EmailSender`, `ImageStorage` (interfaces); `slugify`, `encode_uid/decode_uid` (funciones puras, sin nada que intercambiar) |
| `app/domain/exceptions.py` | Entities | Vocabulario de errores de negocio, sin saber nada de HTTP |
| `app/application/use_cases/` | Use Cases | Un caso de uso = una clase con `execute()`, inyectada con interfaces del dominio |
| `app/infrastructure/persistence/` | Interface Adapters | Implementaciones SQLAlchemy de los repositorios + mappers ORM↔entidad |
| `app/infrastructure/security/`, `email/`, `storage/` | Interface Adapters | Implementaciones concretas de los puertos de servicio |
| `app/infrastructure/db/`, `config.py` | Frameworks & Drivers | Motor de BD, sesión, configuración (pydantic-settings) |
| `app/presentation/api/routers/` | Interface Adapters (controllers) | Endpoints FastAPI — delgados: parsean la petición, llaman un caso de uso, mapean el resultado |
| `app/presentation/api/schemas/` | Interface Adapters | Pydantic — el contrato HTTP público, sin cambios respecto al proyecto original |
| `app/presentation/api/dependencies.py` | Composition Root | Único lugar donde se conectan implementaciones concretas con interfaces |
| `app/presentation/api/mappers.py` | Interface Adapters (presenters) | Traduce entidades/vistas de aplicación a schemas de respuesta |
| `app/presentation/api/error_handlers.py` | Interface Adapters | Traduce excepciones de dominio a la forma HTTP exacta del contrato |

## Principios SOLID — dónde se ven

| Principio | Ejemplo concreto |
|---|---|
| **S** — Responsabilidad única | Cada caso de uso hace una sola cosa (`RegisterUserUseCase`, `AddItemUseCase`...); cada repositorio administra un solo agregado |
| **O** — Abierto/cerrado | Añadir `SqlAlchemyUserRepository` no exige tocar `RegisterUserUseCase`; se puede añadir un `InMemoryUserRepository` (ver `tests/test_ports.py`) sin tocar ningún caso de uso |
| **L** — Sustitución de Liskov | Cualquier implementación de `CategoryRepository` (SQLAlchemy, en memoria, lo que sea) es intercambiable sin romper a quien la usa — se cumplen las mismas poscondiciones |
| **I** — Segregación de interfaces | Puertos pequeños y específicos (`PasswordHasher`, `TokenService`, `EmailSender`, `ImageStorage`) en vez de una única interfaz "infraestructura" |
| **D** — Inversión de dependencias | Los casos de uso dependen de abstracciones (`app.domain.repositories.*`, `app.domain.services.*`); las concreciones (SQLAlchemy, JWT, bcrypt) se inyectan desde `app/presentation/api/dependencies.py`, el *composition root* |

## Contrato HTTP

El contrato público (31 rutas, mismos nombres de campo, mismos formatos de
error) es **idéntico** al de la versión anterior — ver `tests/test_contract.py`.
La migración cambió la organización interna del código, no lo que los
clientes (Kotlin, React Native, Flutter) reciben por la red.

## Verificación de extremo a extremo

uv run pytest tests/ -q              # 88 tests — dominio, puertos, repositorios, HTTP, contrato
uv run alembic check                 # sin migraciones pendientes
docker build -t shopapi .            # imagen construye con la nueva estructura de carpetas
docker compose up -d --build         # API + Postgres reales, probado con curl register/login