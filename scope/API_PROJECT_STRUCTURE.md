rental-api/
├── app/
│   ├── main.py                  # FastAPI app, підключення роутерів
│   ├── config.py                 # Settings (pydantic-settings, env vars)
│   ├── db.py                     # async engine, session factory
│   ├── redis.py                  # redis client
│   ├── celery_app.py             # celery instance + beat schedule
│   ├── security.py               # JWT, хешування паролів
│   ├── exceptions.py             # кастомні exception-класи + handlers
│   │
│   ├── users/
│   │   ├── router.py
│   │   ├── models.py              # SQLAlchemy: User
│   │   ├── schemas.py             # Pydantic: UserCreate, UserOut, TokenOut
│   │   ├── service.py             # бізнес-логіка (register, authenticate)
│   │   └── dependencies.py        # get_current_user
│   │
│   ├── listings/
│   │   ├── router.py
│   │   ├── models.py              # Listing
│   │   ├── schemas.py
│   │   ├── service.py             # create/update/moderate
│   │   └── tasks.py               # index_listing_to_es, invalidate_cache
│   │
│   ├── search/
│   │   ├── router.py
│   │   ├── schemas.py
│   │   ├── service.py             # структурований пошук (Postgres)
│   │   └── es_client.py           # запити до Elasticsearch
│   │
│   ├── favorites/
│   │   ├── router.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── service.py
│   │
│   ├── saved_searches/
│   │   ├── router.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── service.py
│   │   └── tasks.py               # match_saved_searches (beat)
│   │
│   ├── bookings/
│   │   ├── router.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── service.py             # locking logic (Redis + FOR UPDATE)
│   │   └── tasks.py               # release_expi
│   │
│   └── notifications/
│       └── tasks.py               # send_notification (celery, без router)
│
├── alembic/
│   ├── versions/
│   └── env.py
│
├── tests/
│   ├── conftest.py                # фікстури: te
│   ├── listings/
│   │   └── test_listings_api.py
│   ├── bookings/
│   │   └── test_concurrency.py    # тест на race
│   └── search/
│       └── test_search.py
│
├── docker-compose.yml              # api, workerrabbitmq
├── Dockerfile
├── pyproject.toml                  # deps (poetr
├── alembic.ini
├── .env.example
└── README.md