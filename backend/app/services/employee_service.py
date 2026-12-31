from fastapi import Depends
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.employee_repository import EmployeeRepository


class EmptySearchError(Exception):
    pass


class DatabaseError(Exception):
    pass


class EmployeeService:
    def __init__(self, db: Session):
        self.repository = EmployeeRepository(db)

    def search(self, search: str | None) -> list:
        term = None
        if search is not None:
            term = search.strip()
            if not term:
                raise EmptySearchError

        try:
            return self.repository.search(term)
        except SQLAlchemyError as exc:
            raise DatabaseError from exc


def get_employee_service(db: Session = Depends(get_db)) -> EmployeeService:
    return EmployeeService(db)
