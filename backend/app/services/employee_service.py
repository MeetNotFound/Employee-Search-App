from fastapi import Depends
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.errors import DatabaseUnavailableError, EmptySearchError
from app.models.employee import Employee
from app.repositories.employee_repository import EmployeeRepository


class EmployeeService:
    def __init__(self, repository: EmployeeRepository):
        self.repository = repository

    def search_employees(
        self, search: str | None, limit: int, offset: int
    ) -> tuple[list[Employee], int]:
        term = None
        if search is not None:
            term = search.strip()
            if not term:
                raise EmptySearchError()

        try:
            return self.repository.search(term, limit, offset)
        except SQLAlchemyError as exc:
            raise DatabaseUnavailableError() from exc


def get_employee_service(db: Session = Depends(get_db)) -> EmployeeService:
    return EmployeeService(EmployeeRepository(db))
