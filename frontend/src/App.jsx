import SearchBar from "./components/SearchBar";
import EmployeeList from "./components/EmployeeList";
import { useEmployeeSearch } from "./hooks/useEmployeeSearch";

export default function App() {
  const { query, setQuery, status, employees, error, retry } = useEmployeeSearch();

  const showLoader = status === "loading" && employees.length === 0;
  const showUpdating = status === "loading" && employees.length > 0;
  const showError = status === "error";
  const showEmpty = status === "empty";
  const showList = employees.length > 0 && !showError;

  return (
    <div className="app">
      <header className="header">
        <h1>Employee Directory</h1>
        <p>Search employees by name or department</p>
      </header>

      <main className="main">
        <SearchBar value={query} onChange={setQuery} />

        {showUpdating && <p className="hint">Updating results...</p>}

        {showLoader && (
          <div className="state" role="status">
            <span className="spinner" aria-hidden="true"></span>
            <p>Loading employees...</p>
          </div>
        )}

        {showError && (
          <div className="state state--error" role="alert">
            <p>{error}</p>
            <button className="button" onClick={retry}>
              Try again
            </button>
          </div>
        )}

        {showEmpty && (
          <div className="state" role="status">
            <p>No employees found for &ldquo;{query.trim()}&rdquo;</p>
            <small>Try a different name or department.</small>
          </div>
        )}

        {showList && <EmployeeList employees={employees} />}
      </main>
    </div>
  );
}
