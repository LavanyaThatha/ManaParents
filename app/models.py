from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import ForeignKey

from app.database import Base


class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True
    )

    name = Column(String)

    email = Column(
        String,
        unique=True
    )

    password_hash = Column(String)

    role = Column(String)


class ParentProfile(Base):

    __tablename__ = "parent_profiles"

    id = Column(
        Integer,
        primary_key=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id")
    )

    parent_name = Column(String)

    age = Column(Integer)

    phone = Column(String)

    village = Column(String)

    address = Column(String)

    medical_notes = Column(String)

class ProviderProfile(Base):

    __tablename__ = "provider_profiles"

    id = Column(
        Integer,
        primary_key=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id")
    )

    profession = Column(String)

    phone = Column(String)

    village = Column(String)

    experience = Column(Integer)

    verified = Column(String)



class ServiceRequest(Base):

    __tablename__ = "service_requests"

    id = Column(
        Integer,
        primary_key=True
    )

    parent_user_id = Column(Integer)

    provider_id = Column(Integer)

    problem = Column(String)

    status = Column(
        String,
        default="OPEN"
    )




