export default function Pagination({ page, totalPages, total, onChange, disabled }) {
  if (total === 0) return null;

  return (
    <nav className="pagination" aria-label="Pagination">
      <button
        type="button"
        className="button button--ghost"
        onClick={() => onChange(page - 1)}
        disabled={disabled || page <= 1}
      >
        Previous
      </button>
      <span className="pagination__info">
        Page {page} of {totalPages} &middot; {total} employee{total === 1 ? "" : "s"}
      </span>
      <button
        type="button"
        className="button button--ghost"
        onClick={() => onChange(page + 1)}
        disabled={disabled || page >= totalPages}
      >
        Next
      </button>
    </nav>
  );
}
