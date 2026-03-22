"""Unified API response schemas."""
from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """Standard API response wrapper."""
    success: bool = True
    data: T | None = None
    error: str | None = None


class PaginatedData(BaseModel, Generic[T]):
    """Paginated data wrapper."""
    items: list[T]
    total: int
    page: int
    page_size: int


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated API response."""
    success: bool = True
    data: PaginatedData[T] | None = None
    error: str | None = None


def ok(data: Any = None) -> dict:
    """Create a success response."""
    return {"success": True, "data": data, "error": None}


def error(message: str) -> dict:
    """Create an error response."""
    return {"success": False, "data": None, "error": message}


def paginated(items: list, total: int, page: int, page_size: int) -> dict:
    """Create a paginated response."""
    return {
        "success": True,
        "data": {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        },
        "error": None,
    }
