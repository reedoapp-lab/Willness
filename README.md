# Willness member app

Fit Planner 2027 bundle, the member area for buyers of the Willness bundle.
Buyers create an account, enter the licence key from their Gumroad or Etsy receipt,
then open their planner, save progress and download the PDFs. No payments in the app.

## Run locally
    python -m venv .venv && .venv/bin/pip install -r requirements.txt
    ALLOW_TEST_CODES=1 .venv/bin/python app.py      # http://127.0.0.1:8000

## Deploy (Vercel + Supabase)
Environment variables to set in Vercel:
- `DATABASE_URL`: Supabase Postgres connection string (added by the Supabase integration)
- `SECRET_KEY`: long random string
- `SESSION_COOKIE_SECURE=1`
- `APP_URL`: the public address
- `GUMROAD_PRODUCT_VEGETARIAN`, `GUMROAD_PRODUCT_VEGAN`, `GUMROAD_PRODUCT_MEAT`: Gumroad product IDs

## Tests
    python -m unittest test_app -v
