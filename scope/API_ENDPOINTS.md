# API Endpoints

## users (auth)

| Метод | Path | Опис | Auth |
|-------|------|------|------|
| POST | `/auth/register` | реєстрація | — |
| POST | `/auth/login` | видає JWT | — |
| GET | `/users/me` | профіль | required |

## listings

| Метод | Path | Опис | Auth |
|-------|------|------|------|
| POST | `/listings` | створити (status=pending_moderation) | landlord |
| GET | `/listings/{id}` | отримати одне | — |
| PATCH | `/listings/{id}` | оновити (тільки власник) | landlord |
| DELETE | `/listings/{id}` | архівувати | landlord |
| GET | `/listings/my` | список власника + статистика | landlord |

## search

| Метод | Path | Опис | Auth |
|-------|------|------|------|
| GET | `/search?city=&price_min=&price_max=&rooms=&district=&cursor=` | структурований пошук (Postgres + Redis-кеш) | — |
| GET | `/search/text?q=&city=` | повнотекстовий пошук (Elasticsearch) | — |

## favorites

| Метод | Path | Опис | Auth |
|-------|------|------|------|
| POST | `/favorites/{listing_id}` | додати в обране | required |
| DELETE | `/favorites/{listing_id}` | прибрати | required |
| GET | `/favorites` | список обраного | required |

## saved_searches

| Метод | Path | Опис | Auth |
|-------|------|------|------|
| POST | `/saved-searches` | зберегти пошук (filters JSON) | required |
| GET | `/saved-searches` | список моїх збережених | required |
| DELETE | `/saved-searches/{id}` | видалити | required |

## bookings

| Метод | Path | Опис | Auth |
|-------|------|------|------|
| POST | `/bookings` | тримати listing 15 хв | required |
| POST | `/bookings/{id}/confirm` | підтвердити | required |
| DELETE | `/bookings/{id}` | скасувати вручну | required |

## Celery tasks (внутрішні, без HTTP)

- `index_listing_to_es(listing_id)` — тригериться при create/update listing
- `invalidate_search_cache(listing_id)` — тригериться при зміні ціни/статусу
- `release_expired_bookings()` — beat, щохвилини
- `match_saved_searches()` — beat, кожні N хвилин
- `send_notification(user_id, payload)` — відправка (лог/email-заглушка)