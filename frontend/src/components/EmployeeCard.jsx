export default function EmployeeCard({ employee }) {
  return (
    <article className="card">
      <div className="card__top">
        <span className="card__avatar">{employee.name.charAt(0)}</span>
        <div>
          <h3>{employee.name}</h3>
          <p className="card__designation">{employee.designation}</p>
        </div>
      </div>
      <p>
        <strong>Department:</strong> <span className="badge">{employee.department}</span>
      </p>
      <p>
        <strong>Email:</strong> <a href={`mailto:${employee.email}`}>{employee.email}</a>
      </p>
      <p>
        <strong>Joined:</strong> {employee.date_of_joining}
      </p>
    </article>
  );
}
