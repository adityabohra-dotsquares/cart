import uuid
from sqlalchemy import (
    Column,
    String,
    DateTime,
    func,
    ForeignKey,
    DECIMAL,
    JSON,
    TIMESTAMP,
    Integer,
    Boolean,
)
from sqlalchemy.orm import relationship
from database import Base


class Wishlist(Base):
    __tablename__ = "wishlist"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), index=True, nullable=True)
    session_id = Column(String(36), index=True, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    items = relationship(
        "WishlistItem",
        back_populates="wishlist",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class WishlistItem(Base):
    __tablename__ = "wishlist_item"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    wishlist_id = Column(String(36), ForeignKey("wishlist.id", ondelete="CASCADE"))
    is_active = Column(Boolean, default=True)
    available_stock = Column(Integer, nullable=True)
    product_id = Column(String(36), index=True, nullable=True)
    variant_id = Column(String(36), index=True, nullable=True)
    price = Column(DECIMAL(10, 2), nullable=True)
    cost_price = Column(DECIMAL(10, 2), nullable=True)
    sku = Column(String(100), index=True, nullable=True)
    unique_code = Column(String(100), index=True, nullable=True)
    variant_attributes = Column(JSON, nullable=True)
    images = Column(JSON, nullable=True)
    product_name = Column(String(255), nullable=True)  # optional cached copy
    wishlist = relationship("Wishlist", back_populates="items", lazy="selectin")
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), onupdate=func.now())
