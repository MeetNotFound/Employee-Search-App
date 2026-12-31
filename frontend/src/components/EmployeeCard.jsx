function formatDate(isoDate) {
  return new Date(`${isoDate}T00:00:00`).toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export default function EmployeeCard({ employee }) {
  const initial = employee.name.trim().charAt(0).toUpperCase();

  return (
    <article className="employee-card">
      <div className="employee-card__header">
        <span className="employee-card__avatar" aria-hidden="true">
          {initial}
        </span>
        <div>
          <h3 className="employee-card__name">{employee.name}</h3>
          <p className="employee-card__designation">{employee.designation}</p>
        </div>
      </div>

      <dl className="employee-card__details">
        <div>
          <dt>Department</dt>
          <dd>
            <span className="badge">{employee.department}</span>
          </dd>
        </div>
        <div>
          <dt>Email</dt>
          <dd>
            <a href={`mailto:${employee.email}`}>{employee.email}</a>
          </dd>
        </div>
        <div>
          <dt>Joined</dt>
          <dd>{formatDate(employee.date_of_joining)}</dd>
        </div>
      </dl>
    </article>
  );
}
