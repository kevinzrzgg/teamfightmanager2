# Teamfight Manager 2 Database & Meta Tools

Unofficial static SEO site for https://teamfightmanager2.org.

Deploy output lives in `dist/`.

## Site events storage and route contract

`migrations/0001_shipsite_events.sql` is the additive schema for the site's own D1 database: it creates `shipsite_events` (`id`, `name`, `path`, `props`, `occurred_at`, `sid`) plus indexes only. Nothing is dropped or altered and no deletion trigger is installed; deleting rows older than 90 days stays a separate step that needs the owner's explicit consent.

Route contract for the layer that serves the site — `POST /api/_site/events`:

- Accepts one JSON body per browser event with the keys `name`, `path`, `props`, `sid`. `name` matches `^[a-z][a-z0-9_]{1,39}# Teamfight Manager 2 Database & Meta Tools

Unofficial static SEO site for https://teamfightmanager2.org.

; `sid` is the visit id in "session" mode after consent and empty in aggregate mode.
- Inserts one row per accepted POST into `shipsite_events`: `id` = `evt_` + 16 lowercase hex characters, `occurred_at` = the server's ISO time, `props` stored as JSON text.
- Returns 2xx once the row is stored, and 4xx only for a body it refuses (server-only names such as `checkout_started`, `checkout_completed`, `purchase`, `refund`, `paid_task`, `checkout_expired`, `payment_failed` and `checkout_error` get 400 and are never stored). It never answers 404 or 405.
- Current production status: the route answers 405 because the event handler is not deployed at the hosting layer. Serving the route requires deployment/hosting-layer access that Shipsite handles separately; nothing in this repository can enable it on its own, and no handoff document substitutes for that access.
