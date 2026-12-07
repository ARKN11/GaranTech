# GaranTech Frontend — Feature 01

A responsive, Persian RTL customer interface for submitting a mobile or laptop repair request without creating an account.

## Requirements

- Python 3 (for the static development server)
- Node.js 18+ (for the validation tests)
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

The tests cover required fields, supported device types, Persian/Arabic digits in phone numbers, optional fields, and the request payload shape.

## API integration

The API adapter is isolated in `src/api.js`; configuration is in `src/config.js`.

- Default: `API_MODE = "mock"`. A short simulated delay returns a mock response with the contract fields `message`, `tracking_code`, `status`, and `created_at`.
- Real API: set `API_MODE = "real"` and configure `API_BASE_URL` in `src/config.js`. The adapter sends JSON to `POST /api/v1/requests`.

The request body follows the Feature 01 contract exactly:

```json
{
  "full_name": "Ali Ahmadi",
  "phone_number": "09123456789",
  "device": {
    "device_type": "LAPTOP",
    "brand": "Lenovo",
    "model": "ThinkPad T14",
    "serial_number": "ABC123456"
  },
  "problem_description": "The laptop does not turn on."
}
```

The API server must allow the frontend origin through CORS when the frontend and backend use different origins. The UI handles HTTP 422, 409, other server errors, and network failures. FastAPI validation error arrays are mapped to field-level messages when their locations match the contract fields.

## Scope

Includes the Feature 01 request form, client-side validation, loading/submission lock, mock/real API adapter, success state, and delivery instructions. Customer authentication, request tracking (Feature 09), and staff workflows are not implemented.
