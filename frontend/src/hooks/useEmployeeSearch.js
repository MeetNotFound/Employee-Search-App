import { useEffect, useState } from "react";
import { fetchEmployees } from "../api/employeeApi";

const DEBOUNCE_MS = 350;

export function useEmployeeSearch() {
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");
  const [retryKey, setRetryKey] = useState(0);
  const [state, setState] = useState({ status: "loading", employees: [], error: null });

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedQuery(query.trim()), DEBOUNCE_MS);
    return () => clearTimeout(timer);
  }, [query]);

  useEffect(() => {
    const controller = new AbortController();

    setState((prev) => ({ ...prev, status: "loading", error: null }));

    fetchEmployees(debouncedQuery, controller.signal)
      .then((employees) => {
        setState({
          status: employees.length > 0 ? "success" : "empty",
          employees,
          error: null,
        });
      })
      .catch((error) => {
        if (error.name === "AbortError") return;
        setState((prev) => ({
          status: "error",
          employees: prev.employees,
          error: error.message,
        }));
      });

    return () => controller.abort();
  }, [debouncedQuery, retryKey]);

  return {
    query,
    setQuery,
    ...state,
    retry: () => setRetryKey((key) => key + 1),
  };
}
