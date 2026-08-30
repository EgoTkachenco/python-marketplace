Компоненти

                        ┌─────────────┐
                        │   Client    │
                        └──────┬──────┘
                               │ HTTP
                        ┌──────▼──────┐
                        │   FastAPI   │◄─────────┐
                        │  (API app)  │          │
                        └───┬────┬────┘          │
                            │    │               │
              ┌─────────────┘    └──────────┐    │
              │                             │    │
       ┌──────▼──────┐              ┌───────▼────┴───┐
       │  PostgreSQL │              │     Redis      │
       │ (джерело    │              │ (кеш + locks + │
       │  правди)    │              │  rate limit)   │
       └──────┬──────┘              └────────────────┘
              │
              │ (events / outbox)
              │
       ┌──────▼───────────────────────────┐
       │           RabbitMQ               │
       └──────┬─────────────────┬─────────┘
              │                 │
      ┌───────▼────────┐  ┌──────▼────────┐
      │ Celery worker  │  │ Celery beat   │
      │ (async tasks)  │  │ (scheduler)   │
      └───────┬────────┘  └──────┬────────┘
              │                  │
      ┌───────▼────────┐  ┌──────▼─────────┐
      │ Elasticsearch  │  │ saved-search   │
      │ (sync index)   │  │ matcher →      │
      └────────────────┘  │ notifications  │
                          └────────────────┘

Потоки даних

1. Запис (власник створює/змінює оголошення)
FastAPI → Postgres (write) → подія в RabbitMQ → Celery worker асинхронно: (а) індексує в Elasticsearch, (б) інвалідує відповідні ключі в Redis.

Postgres — єдине джерело правди. ES і Redis — похідні, eventually consistent, і це свідоме рішення (не хочу блокувати запис синхронною індексацією).

2. Читання (орендар шукає/фільтрує)
FastAPI → Redis (cache hit? → віддати) → якщо miss: Postgres (структуровані фільтри: ціна/район/кімнати) або Elasticsearch (повнотекстовий пошук) → покласти в Redis → віддати.

3. Бронювання (concurrency-критичний шлях)
FastAPI бере Redis lock на listing_id → перевіряє(UPDATE, статус listing) → якщо успішно, ставить у Celery відкладену задачу "звільнити бронь через 15 хв" (Celery ETA-задача або beat, що періодично шукає прострочені holds).

4. Сповіщення про saved search
Celery beat (раз на N хвилин) → запит у Postgres/ій інтервал → matching проти SavedSearch → длякожного матчу кладе задачу в чергу → Celery worker відправляє нотифікацію.

Ключові архітектурні рішення (те, що питатимуть на співбесіді)

- Postgres = source of truth, 
    ES/Redis = derived state — свідомо йду на eventual consistency заради швидкості запису й читання
- Async обробка через Celery замість inline — індексація/нотифікації не блокують відповідь API
- Redis lock + Postgres row lock разом — Redis для швидкого "fail fast" (не піти зайвий раз у Postgres), Postgres FOR UPDATE як remaining source of truth для узгодженості
- Кеш-інвалідація подієва, не по TTL — точна інвалідація при записі, TTL тільки як fallback-запобіжник