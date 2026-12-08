import uuid
from datetime import datetime

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.property import Buyer, Developer, Project, Unit

# Synthetic data only. "+2000..." is not a valid Egyptian mobile prefix on purpose.
FAKE_PHONE = "+200000000001"


def test_create_property_chain(db_session):
    developer = Developer(name="Test Developer")
    project = Project(developer=developer, name="Nile Heights", escrow_account=None)
    unit = Unit(project=project, code="A-101")
    db_session.add(developer)
    db_session.commit()
    db_session.expire_all()  # forget the Python objects, so relationships reload from the DB

    loaded = db_session.get(Unit, unit.id)
    assert loaded.code == "A-101"
    assert loaded.project.name == "Nile Heights"
    assert loaded.project.developer.name == "Test Developer"
    assert [p.name for p in loaded.project.developer.projects] == ["Nile Heights"]
    assert [u.code for u in loaded.project.units] == ["A-101"]


def test_ids_are_uuids_and_created_at_is_set(db_session):
    developer = Developer(name="Test Developer")
    db_session.add(developer)
    db_session.flush()
    db_session.refresh(developer)  # read back created_at, which Postgres filled in

    assert isinstance(developer.id, uuid.UUID)
    assert isinstance(developer.created_at, datetime)
    assert developer.created_at.tzinfo is not None


def test_unit_code_unique_per_project(db_session):
    developer = Developer(name="Test Developer")
    first = Project(developer=developer, name="Nile Heights")
    second = Project(developer=developer, name="Palm Gardens")
    db_session.add_all([Unit(project=first, code="A-101"), Unit(project=second, code="A-101")])
    db_session.flush()  # same code in two different projects is fine

    db_session.add(Unit(project=first, code="A-101"))
    with pytest.raises(IntegrityError):
        db_session.flush()  # same code twice in one project is rejected by the database


def test_buyer_belongs_to_developer(db_session):
    developer = Developer(name="Test Developer")
    buyer = Buyer(developer=developer, full_name="Test Buyer", phone=FAKE_PHONE)
    db_session.add(buyer)
    db_session.flush()

    assert buyer.developer_id == developer.id
    assert developer.buyers == [buyer]
    assert buyer.whatsapp_opt_in is False  # nobody is messaged until they opt in
