"""All ORM models.

Import every model module here: Alembic's autogenerate only sees tables whose
classes have been imported when it reads `Base.metadata`.
"""

from app.models.base import Base, Timestamps, UUIDPk
from app.models.property import Buyer, Developer, Project, Unit

__all__ = ["Base", "Buyer", "Developer", "Project", "Timestamps", "UUIDPk", "Unit"]
