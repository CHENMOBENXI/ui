# Vue Frontend

This directory contains the new Vue 3 frontend for the project.

## Stack

- `Vue 3`
- `Vite`
- `Vue Router`
- `Pinia`

## Development

1. Install dependencies:
   `npm install`
2. Start the dev server:
   `npm run dev`
3. Keep the Flask backend running on `http://127.0.0.1:5000`

Vite proxies `/api` requests to the Flask backend.

## Build

1. Run `npm run build`
2. Flask will automatically serve `frontend-vue/dist` if that folder exists
3. If `dist` does not exist, Flask falls back to the legacy `frontend/` pages

## Migration Status

- User-side pages migrated to Vue:
  - login
  - dashboard
  - exam
  - wrong questions
- Admin page is still legacy and exposed at `/legacy-admin`
