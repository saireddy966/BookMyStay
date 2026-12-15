# BookMyStay

BookMyStay is a Django REST and React hotel booking application. Guests can discover and book rooms, hosts can manage listings and stays, and administrators use Django admin.

## How the stack fits together

The React frontend in `frontend/` runs on Vite. React Router handles browser navigation, and a shared Axios client in `frontend/src/services/api.js` sends HTTP requests to Django REST Framework. In development the browser uses Vite?s same-origin proxy, configured with `BOOKMYSTAY_API_TARGET` in `frontend/.env`. Django hosts the staff admin separately and allows the configured frontend origins through CORS.

The Python backend in `backend/` validates requests with DRF serializers and uses Django models and migrations to manage the SQLite database. PostgreSQL can be configured for deployment. JWTs identify signed-in API users, and backend permissions enforce guest and host roles and resource ownership.

For example, submitting checkout sends a POST request to `/api/orders/checkout/`. Django checks the guest's cart, reads current room prices and availability, creates the booking in a database transaction, and returns JSON that React uses to show the booking details.

## Run locally

Use Python 3.12+ and Node.js 22.12+ (or 20.19+). Open two terminals in the BookMyStay directory.

**Backend**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "from pathlib import Path; from secrets import token_urlsafe; p = Path('.env'); p.write_text(p.read_text() + 'DJANGO_SECRET_KEY=' + token_urlsafe(48) + chr(10))"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver 8000
```

If you already have a backend `.env`, keep it and skip the copy and key-generation steps. With debug enabled and no configured key, Django generates a process-local key and sessions expire on restart. On macOS or Linux, use `cp` and `.venv/bin/python`.

**Frontend**

```powershell
cd frontend
Copy-Item .env.example .env
npm.cmd ci
npm.cmd run dev
```

Open [BookMyStay](http://localhost:5173). Vite proxies `/api/`, room media, and [Django admin](http://localhost:5173/admin/) to the backend configured in `frontend/.env`. Django admin uses a separate staff login. CORS allows the two standard localhost forms on port 5173.

## Demo data

Run `python manage.py seed_demo` in the backend with its environment active. This creates 54 sample rooms and the accounts below. The three accounts below use the password `Stay!Demo2026` on a freshly seeded database.

| Username | Role |
| --- | --- |
| `demo_guest` | Browse, book, and cancel eligible stays |
| `demo_host` | Manage sample listings, customer bookings, and sales |
| `demo_admin` | Manage users, hosts, rooms, bookings, and payments in Django admin |

The command also creates two demo hosts, `Priya` and `Arjun`, each with the local demo password `secret123`. The command requires development mode. To create a separate admin account, run `python manage.py createsuperuser`. The fictional demo stays use AI-generated images inspired by each room and property. Their assets and generation prompts are in `backend/rooms/demo_photos/v2/`. Run `seed_demo` to update older demo galleries. The landing-page photo is from Unsplash.

## API

Send JSON unless uploading a room photo, which uses multipart form data. Use repeated `photo_uploads` fields to add several images together and `remove_photos` to remove gallery images by ID. Each room accepts up to eight uploaded photos, including its cover. The browser signs in with two HTTP-only cookies. Browser session requests that change data send `X-BookMyStay-Session: 1`. API clients can also sign in without that header and send `Authorization: Bearer <access>` for private routes.

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/users/register/` | Register with username, email, password and guest or host role |
| POST | `/api/users/login/` | Exchange username and password for a JWT pair |
| POST | `/api/users/refresh/` | Rotate a refresh token using `refresh` |
| POST | `/api/users/logout/` | Blacklist the current refresh token and clears browser cookies with HTTP 205 |
| GET | `/api/users/me/` | Read the signed-in profile |
| POST | `/api/users/password-reset/` | Request a reset link with `email` |
| POST | `/api/users/password-reset/confirm/` | Set a new password with `uid`, `token`, and `new_password` |
| GET | `/api/rooms/` | Browse public rooms in pages of five |
| GET | `/api/rooms/suites/` | View suites as a signed-in user |
| GET | `/api/rooms/suggestions/?q=ko` | Suggest listed destinations and properties after two characters |
| GET | `/api/rooms/{id}/` | View a listed room |
| POST | `/api/rooms/` | Create a room as a host |
| PATCH, DELETE | `/api/rooms/{id}/` | Edit or archive an owned room |
| GET | `/api/cart/` | Read the guest cart and server-calculated total |
| POST | `/api/cart/add/` | Set nights for a selected room using `room` and `quantity` |
| GET, PATCH, DELETE | `/api/cart/items/{id}/` | View, update nights, or remove an owned cart item |
| POST | `/api/orders/checkout/` | Book the cart using `check_in` (YYYY-MM-DD), `address`, optional `meal_plan`, and optional `payment_method` |
| GET | `/api/orders/`, `/api/orders/{id}/` | Read the guest's bookings |
| POST | `/api/orders/{id}/cancel/` | Cancel eligible stays in an owned booking |
| GET | `/api/host/rooms/` | View owned rooms, including archived rooms |
| GET | `/api/host/dashboard/` | View booking counts and monthly sales totals |
| GET | `/api/host/orders/` | View reserved stays for the signed-in host |
| PATCH | `/api/host/orders/{id}/` | Update an owned stay with `status`; the ID identifies a stay within a booking |

Room filters are `search`, `stay_type`, `city`, `min_price`, `max_price`, `min_rating`, and `ordering` (`price`, `rating`, or `id`, with an optional minus sign for descending order).

Each listing represents one bookable room. A cart can include multiple rooms with a shared check-in date and 1?30 nights per room. Checkout reserves each date range and detects conflicts in a database transaction. When a guest places an order, each room?s owner sees a pending request under Customer bookings. Confirming a request updates the guest?s booking status. Set `MAIN_HOST_USERNAME` in `backend/.env` to an existing host account to let that account review and confirm requests across all listings. Listing owners retain their room controls and can confirm their own requests. Create the designated account through Django admin on a fresh database before enabling the role. Public registration reserves that username once configured. The host dashboard shows the pending count. Guests can cancel pending or confirmed stays before check-in. An archived room disappears from public search while its booking history stays available.

Guests can choose cash, UPI, or card at the property. Checkout records the selection as unpaid and collects no payment details. Existing bookings using `pay_at_property` remain valid. My bookings numbers each guest?s bookings starting at 1. The guest receipt also shows the shared booking reference, such as `BMS-000123`, which hosts use to find the same booking. Prices are in INR.

## Test password recovery locally

1. Register a temporary guest or host account using an email you can recognize.
2. On the sign-in page, choose **Forgot password?**, enter the account email, and select **Send reset link**.
3. In development, Django saves the email under `backend/.local-reset-mail/`. Open the latest message file and copy the entire reset URL, including the part starting with `#`, into your browser.
4. Set a new password and sign in with it. The reset link expires after one hour and can only be used once.

To send real email, set `FRONTEND_URL` to the public React origin and configure the SMTP settings in `backend/.env` using `backend/.env.example` as a reference. Restart Django after editing the environment. Requests for unknown addresses return the same confirmation message. A successful password reset invalidates existing API tokens for that account.

## Walk through and test each stage

Use Codex to help trace code, explain errors, or suggest a test. Run each stage yourself after completing [local setup](#run-locally). Record the action, expected result, actual result, and the file or endpoint responsible. Use the local demo database for booking and room changes.

| Stage | What to run or try | What to verify |
| --- | --- | --- |
| 1. Start both apps | Run the backend and frontend commands in separate terminals. Open the homepage and `/api/rooms/`. | Vite serves the React page, and Django returns the seeded room records as JSON. |
| 2. Inspect the database | From `backend/`, run `python manage.py showmigrations` and `python manage.py shell -c "from django.db import connection; from rooms.models import Room; print(connection.vendor, Room.objects.count())"` using your project Python. | Migrations are applied. A freshly seeded SQLite database reports 54 rooms. |
| 3. Browse and filter | Search for Goa, apply rating or price filters, turn on dark mode, and open a room. In your browser's Network tab, inspect the room requests. | Filters appear in the API query string, the displayed rooms match the response, and switching themes updates the page. |
| 4. Check authentication and roles | Open `/cart` while signed out. Sign in as the demo guest, then separately as the demo host. | Signed-out users are directed to sign in. Guest and host accounts see their own workflows. Inspect `/api/users/me/` in the Network tab to see the signed-in profile. |
| 5. Make a booking | As the guest, add a room for two nights. Check out with a future date, review My bookings, then cancel the stay. | The total equals twice the nightly price, checkout empties the cart, and the booking changes from pending to cancelled. |
| 6. Check host and admin views | As the host, create a test listing, verify it appears in Explore stays, then archive it. Open Django admin with the demo admin account. | Archived rooms disappear from public search. The host can see their listings and bookings, and the staff admin can inspect platform records. |
| 7. Run repeatable checks | Run `python manage.py test` in the backend environment and `npm.cmd run build` in the frontend. | The Django tests cover authentication, permissions, booking conflicts, cancellation, uploads, and admin access. Vite creates a production bundle in `frontend/dist/`. |

### Interview practice

- Trace a room search from a React component through Axios, Django filters, and the database, then back to the rendered list.
- Explain the difference between authentication and authorization using guest sign-in and host room ownership.
- Explain why checkout uses prices from the database and how the transaction handles overlapping reservations.
- Demonstrate one successful flow and one rejected request. Describe what you observed in the browser or terminal and where you traced it in the code.

## Checks and deployment configuration

- Backend from `backend/` with the environment active: `python manage.py check`, `python manage.py makemigrations --check --dry-run`, and `python manage.py test`.
- Frontend from `frontend/`: `npm.cmd run build`.
- SQLite is the default. For PostgreSQL, install `psycopg[binary]` and set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_PORT`. Apply migrations against the chosen database.
- For deployment set `DJANGO_DEBUG=0`, provide a persistent `DJANGO_SECRET_KEY`, configure `DJANGO_ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS`, and serve the frontend and API on the same origin or configure `VITE_API_BASE_URL` for a same-site API. Serve static files and media through the deployment's web server, and route frontend paths to `index.html`.

### Deploy the backend and frontend separately

The GitHub repository contains both apps. Use the root directory shown for each service when importing the repository.

| Setting | Render backend | Vercel frontend |
| --- | --- | --- |
| Root directory | `BookMyStay/backend` | `BookMyStay/frontend` |
| Runtime | Python 3.13 | Node.js 22 |
| Build command | `pip install -r requirements-production.txt && python manage.py collectstatic --noinput` | `npm run build` |
| Start command | `python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT` | Vite static deployment |
| Output directory | Managed by Django | `dist` |

1. Create a Render PostgreSQL database. Create a Render Python **Web Service** and connect this repository. Set `PYTHON_VERSION=3.13.17`, `DJANGO_DEBUG=0`, and generate a unique `DJANGO_SECRET_KEY` in the Render dashboard. Set `DJANGO_ALLOWED_HOSTS` to the Render backend hostname without the scheme. Use the database's internal connection details for `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_PORT`. Verify that your Render URL returns JSON at `/api/rooms/`.
2. Import the same repository into Vercel and choose the Vite framework. Set `BOOKMYSTAY_BACKEND_URL` to the Render HTTPS origin, without `/api`. Leave `VITE_API_BASE_URL` unset. The Vercel rewrites forward API calls under the frontend origin, so the app's sign-in cookies work without third-party cookies. They also support direct navigation to React routes like `/rooms`.
3. On Render, set `FRONTEND_URL` and `CORS_ALLOWED_ORIGINS` to the Vercel HTTPS origin and redeploy. Configure SMTP separately to enable password-reset emails.
4. For room photo uploads, configure an S3 bucket and set `AWS_STORAGE_BUCKET_NAME`, `AWS_S3_REGION_NAME`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` on Render. The bucket can remain private. Django generates signed photo URLs. Render's default filesystem is ephemeral, so uploaded photos need persistent storage.
5. The PostgreSQL database starts empty. Create a host using the normal registration page and add a stay. To enable the cross-property booking inbox, set `MAIN_HOST_USERNAME` on Render to the exact username of an existing host. Create an admin with `python manage.py createsuperuser` from a shell that has the hosted database settings. Local demo accounts and the SQLite database are separate from this deployment.
6. Open the Vercel URL, sign in, reload the page to check the session, and open `/rooms` directly to check deep links. Verify photos after configuring storage, and test checkout and host confirmation with separate accounts.

Render and Vercel setup instructions are available in the [Django deployment guide](https://render.com/docs/deploy-django) and the [Vite deployment guide](https://vercel.com/docs/frameworks/frontend/vite).
