from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class EmployeeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    department: str
    designation: str
    date_of_joining: date


class EmployeeListResponse(BaseModel):
    items: list[EmployeeRead]
    total: int = Field(description="Total number of employees matching the query")
    limit: int
    offset: int


class ErrorResponse(BaseModel):
    detail: str
    code: str
