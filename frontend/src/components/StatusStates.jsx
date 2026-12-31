export function LoadingState() {
  return (
    <div className="state state--loading" role="status">
      <span className="spinner" aria-hidden="true" />
      <p>Loading employees...</p>
    </div>
  );
}

export function EmptyState({ query }) {
  return (
    <div className="state state--empty" role="status">
      <span className="state__emoji" aria-hidden="true">
        🔍
      </span>
      <p>
        No employees found{query ? (
          <>
            for <strong>&ldquo;{query}&rdquo;</strong>
          </>
        ) : null}
      </p>
      <small>Try a different name or department.</small>
    </div>
  );
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="state state--error" role="alert">
      <span className="state__emoji" aria-hidden="true">
        ⚠️
      </span>
      <p>{message}</p>
      <button type="button" className="button" onClick={onRetry}>
        Try again
      </button>
    </div>
  );
}
