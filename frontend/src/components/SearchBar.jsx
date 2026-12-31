export default function SearchBar({ value, onChange }) {
  return (
    <div className="search-bar">
      <input
        type="search"
        placeholder="Search by name or department..."
        value={value}
        onChange={(event) => onChange(event.target.value)}
        aria-label="Search employees"
        autoComplete="off"
      />
      {value && (
        <button type="button" className="clear" onClick={() => onChange("")} aria-label="Clear search">
          &times;
        </button>
      )}
    </div>
  );
}
