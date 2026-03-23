from sqlalchemy import Column, String
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class DimCustomers(Base):
    __tablename__ = "dim_customers"

    customer_id          = Column(String, primary_key=True)
    name                 = Column(String, nullable=False)
    email                = Column(String, nullable=False)
    country              = Column(String)
    acquisition_channel  = Column(String)
    created_at           = Column(String)