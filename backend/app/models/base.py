"""Base model class with common fields."""
import uuid
from datetime import datetime
from typing import Annotated

from sqlalchemy import DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

# Type alias for UUID primary key
uuid_pk = Annotated[
    uuid.UUID,
    mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.gen_random_uuid(),
    ),
]

# Type alias for created_at timestamp
created_at_timestamp = Annotated[
    datetime,
    mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        server_default=func.current_timestamp(),
    ),
]

# Type alias for updated_at timestamp
updated_at_timestamp = Annotated[
    datetime,
    mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        server_default=func.current_timestamp(),
        onupdate=datetime.utcnow,
    ),
]


class TimestampMixin:
    """Mixin that adds created_at and updated_at timestamps."""

    created_at: Mapped[created_at_timestamp]
    updated_at: Mapped[updated_at_timestamp]


class BaseModel(Base, TimestampMixin):
    """Abstract base model with UUID primary key and timestamps."""

    __abstract__ = True

    id: Mapped[uuid_pk]
