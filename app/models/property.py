"""Property side of the ledger: who sells (developer), what (project, unit), to whom (buyer)."""

import uuid

from sqlalchemy import ForeignKey, String, UniqueConstraint, false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, Timestamps, UUIDPk


class Developer(UUIDPk, Timestamps, Base):
    """A real-estate company. Every other table traces back to one (future multi-tenancy)."""

    __tablename__ = "developer"

    name: Mapped[str] = mapped_column(String(200))

    projects: Mapped[list["Project"]] = relationship(back_populates="developer")
    buyers: Mapped[list["Buyer"]] = relationship(back_populates="developer")


class Project(UUIDPk, Timestamps, Base):
    """A compound or building the developer sells units in."""

    __tablename__ = "project"

    developer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("developer.id"), index=True)
    name: Mapped[str] = mapped_column(String(200))
    # Escrow account for the draft escrow law; most projects don't have one yet.
    escrow_account: Mapped[str | None] = mapped_column(String(50))

    developer: Mapped[Developer] = relationship(back_populates="projects")
    units: Mapped[list["Unit"]] = relationship(back_populates="project")


class Unit(UUIDPk, Timestamps, Base):
    """One apartment, villa or shop. Its code is unique inside its project only."""

    __tablename__ = "unit"
    __table_args__ = (UniqueConstraint("project_id", "code"),)

    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("project.id"))
    code: Mapped[str] = mapped_column(String(50))

    project: Mapped[Project] = relationship(back_populates="units")


class Buyer(UUIDPk, Timestamps, Base):
    """A customer of one developer. Opted out of WhatsApp until they say yes."""

    __tablename__ = "buyer"

    developer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("developer.id"), index=True)
    full_name: Mapped[str] = mapped_column(String(200))
    phone: Mapped[str] = mapped_column(String(20))
    # default= covers inserts through the ORM; server_default= covers raw SQL too.
    whatsapp_opt_in: Mapped[bool] = mapped_column(default=False, server_default=false())

    developer: Mapped[Developer] = relationship(back_populates="buyers")
