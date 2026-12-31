const BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/+$/, "");

export async function fetchEmployees(search, signal) {
  const params = new URLSearchParams();
  if (search) params.set("search", search);

  const response = await fetch(`${BASE_URL}/employees?${params}`, {
    signal,
    headers: { Accept: "application/json" },
  });

  const body = await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(body?.detail ?? "Something went wrong. Please try again.");
  }

  return body;
}
