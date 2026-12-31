import { useCallback, useEffect, useRef, useState } from "react";
import { fetchEmployees } from "../api/employeeApi";

const DEBOUNCE_MS = 350;
export const PAGE_SIZE = 20;

const INITIAL_STATE = {
  status: "loading",
  employees: [],
  total: 0,
  error: null,
};

export function useEmployeeSearch() {
  const [query, setQuery] = useState("");
  const [debouncedQuery, setDebouncedQuery] = useState("");
  const [page, setPage] = useState(1);
  const [reloadKey, setReloadKey] = useState(0);
  const [state, setState] = useState(INITIAL_STATE);
  const abortRef = useRef(null);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedQuery(query.trim()), DEBOUNCE_MS);
    return () => clearTimeout(timer);
  }, [query]);

  const handleQueryChange = useCallback((value) => {
    setQuery(value);
    setPage(1);
  }, []);

  const retry = useCallback(() => setReloadKey((key) => key + 1), []);

  useEffect(() => {
    const controller = new AbortController();
    abortRef.current = controller;

    setState((prev) => ({ ...prev, status: "loading", error: null }));

    fetchEmployees({
      search: debouncedQuery,
      limit: PAGE_SIZE,
      offset: (page - 1) * PAGE_SIZE,
      signal: controller.signal,
    })
      .then((data) => {
        setState({
          status: data.items.length > 0 ? "success" : "empty",
          employees: data.items,
          total: data.total,
          error: null,
        });
      })
      .catch((error) => {
        if (error.name === "AbortError") return;
        setState((prev) => ({
          status: "error",
          employees: prev.employees,
          total: prev.total,
          error: error.message,
        }));
      });

    return () => controller.abort();
  }, [debouncedQuery, page, reloadKey]);

  const totalPages = Math.max(1, Math.ceil(state.total / PAGE_SIZE));

  return {
    query,
    page,
    totalPages,
    ...state,
    setQuery: handleQueryChange,
    setPage,
    retry,
  };
}
