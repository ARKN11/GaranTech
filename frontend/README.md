# GaranTech Frontend — Feature 01

A responsive, Persian RTL customer interface for submitting a mobile or laptop repair request without creating an account.

## Requirements

- Python 3 (for the static development server)
- Node.js 18+ (for the tests)
- No frontend framework or runtime package dependencies

## Run locally

From the repository root:

```bash
cd frontend
python -m http.server 5173
```

Open [http://localhost:5173](http://localhost:5173).

The page uses a Google-hosted Vazirmatn font when online and falls back to system fonts when offline.

## Run tests

From the `frontend` directory:

```bash
npm test
```

On PowerShell, if the execution policy blocks `npm.ps1`, use:

```powershell
npm.cmd test
```

The automated tests cover required fields, supported device types, Persian/Arabic digits, optional values, payload shape, the HTTP 201 response contract, field-level 422 errors, generic 409 handling, HTTP 500, and network failures.

## API configuration

Configuration is isolated in `src/config.js`:

- `API_MODE = "mock"` keeps Mock Mode enabled by default.
- `API_MODE = "real"` enables the real API adapter when integration is approved.
- `API_BASE_URL` is configurable and currently defaults to `http://localhost:8067`.
- The request endpoint is `/api/v1/requests`.

The adapter sends the Feature 01 payload as JSON and expects HTTP 201 with `message`, `tracking_code`, `status`, and `created_at`. It handles 422 field validation errors, a cause-neutral 409 conflict, HTTP 500, other server errors, network failures, and malformed success responses.

The API server must allow the frontend origin through CORS when the frontend and backend use different origins. Real API mode remains disabled until the backend endpoint and CORS configuration are ready.

## Manual browser verification

The static server successfully served the page and its JavaScript/CSS assets. Interactive browser checks are still pending:

- Valid mobile and laptop submissions
- Required-field validation
- Server-side errors on optional `brand` and `serial_number`
- Loading state and duplicate-submission prevention
- Success panel and new-request reset
- Error states for 422, 409, 500, and network failure

## Scope

Includes the Feature 01 request form, client-side validation, loading/submission lock, mock/real API adapter, success state, and delivery instructions. Customer authentication, request tracking (Feature 09), and staff workflows are not implemented.
