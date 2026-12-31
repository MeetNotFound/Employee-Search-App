import { API_BASE_URL } from "../config";

export class ApiError extends Error {
  constructor(message, status, code) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

export async function fetchEmployees({ search = "", limit = 20, offset = 0, signal }) {
  const params = new URLSearchParams();
  if (search) params.set("search", search);
  params.set("limit", String(limit));
  params.set("offset", String(offset));

  const response = await fetch(`${API_BASE_URL}/employees?${params.toString()}`, {
    signal,
    headers: { Accept: "application/json" },
  });

  let body = null;
  try {
    body = await response.json();
  } catch {
    body = null;
  }

  if (!response.ok) {
    throw new ApiError(
      body?.detail ?? `Request failed with status ${response.status}`,
      response.status,
      body?.code
    );
  }

  return body;
}
