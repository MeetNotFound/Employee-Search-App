const rawBaseUrl = import.meta.env.VITE_API_BASE_URL;

if (!rawBaseUrl) {
  console.warn(
    "VITE_API_BASE_URL is not set. Copy .env.example to .env and define the backend base URL."
  );
}

export const API_BASE_URL = (rawBaseUrl ?? "").replace(/\/+$/, "");
