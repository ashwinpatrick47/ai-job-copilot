from sqlalchemy.orm import Mapped, mapped_column
from datetime import date
from sqlalchemy import func


from app.db import Base

class Application(Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True)
    company: Mapped[str]
    role: Mapped[str]
    status: Mapped[str] = mapped_column(default="ongoing")
    applied_at: Mapped[date] = mapped_column(server_default=func.current_date())
    notes: Mapped[str | None]