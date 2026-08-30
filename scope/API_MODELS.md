---

Моделі даних

```
User
  id: UUID
  email: str (unique)
  hashed_password: str
  role: enum(tenant, landlord)
  created_at: datetime

Listing
  id: UUID
  owner_id: FK(User)
  title: str
  description: text
  price: int
  currency: str
  rooms: int
  city: str
  district: str | null
  lat, lng: float
  status: enum(draft, pending_moderation, published, archived)
  created_at, updated_at: datetime

Favorite
  user_id: FK(User)
  listing_id: FK(Listing)
  created_at: datetime
  # composite PK (user_id, listing_id)

SavedSearch
  id: UUID
  user_id: FK(User)
  filters: JSONB   # {city, price_min, price_max, rooms, district}
  created_at: datetime
  last_notified_at: datetime | null

Booking
  id: UUID
  listing_id: FK(Listing)
  user_id: FK(User)
  status: enum(held, confirmed, cancelled, expired)
  held_until: datetime
  created_at: datetime
```

---