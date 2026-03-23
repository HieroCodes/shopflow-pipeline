from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, ForeignKey
from models.dim_customers import Base


class FactOrders(Base):
    __tablename__ = "fact_orders"

    order_id           = Column(String, primary_key=True)
    customer_id        = Column(String, ForeignKey("dim_customers.customer_id"))
    product_id         = Column(String, ForeignKey("dim_products.product_id"))
    order_date         = Column(DateTime)
    quantity           = Column(Integer)
    amount             = Column(Float)
    total_eur          = Column(Float)
    currency           = Column(String)
    status             = Column(String)
    source             = Column(String)
    is_negative_amount = Column(Boolean, default=False)