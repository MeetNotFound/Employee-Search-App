import Pagination from "./components/Pagination";
import SearchBar from "./components/SearchBar";
import EmployeeList from "./components/EmployeeList";
import { EmptyState, ErrorState, LoadingState } from "./components/StatusStates";
import { useEmployeeSearch } from "./hooks/useEmployeeSearch";

export default function App() {
  const {
    query,
    page,
    totalPages,
    status,
    employees,
    total,
    error,
    setQuery,
    setPage,
    retry,
  } = useEmployeeSearch();

  const isLoading = status === "loading";
  const showLoader = isLoading && employees.length === 0;
  const showError = status === "error";
  const showEmpty = status === "empty";
  const showResults = (status === "success" || isLoading) && employees.length > 0;

  return (
    <div className="app">
      <header className="app__header">
        <div className="app__header-inner">
          <h1>Employee Directory</h1>
          <p>Search employees by name or department</p>
        </div>
      </header>

      <main className="app__main">
        <SearchBar value={query} onChange={setQuery} />

        {isLoading && employees.length > 0 && (
          <p className="searching-hint" role="status">
            Updating results...
          </p>
        )}

        {showLoader && <LoadingState />}
        {showError && <ErrorState message={error} onRetry={retry} />}
        {showEmpty && <EmptyState query={query.trim()} />}
        {showResults && <EmployeeList employees={employees} />}

        {!showError && (
          <Pagination
            page={page}
            totalPages={totalPages}
            total={total}
            onChange={setPage}
            disabled={isLoading}
          />
        )}
      </main>

      <footer className="app__footer">
        Internal tool &middot; Employee Directory
      </footer>
    </div>
  );
}
