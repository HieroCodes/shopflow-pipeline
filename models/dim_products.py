from sqlalchemy import Column, String, Float
from models.dim_customers import Base


class DimProducts(Base):
    __tablename__ = "dim_products"

    product_id      = Column(String, primary_key=True)
    name            = Column(String, nullable=False)
    category        = Column(String)
    vendor_id       = Column(String)
    base_price_eur  = Column(Float)