import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    ForeignKey,
    Boolean,
    DECIMAL,
    TIMESTAMP,
    func,
)
from sqlalchemy.orm import relationship
from database import Base


class Tax(Base):
    __tablename__ = "taxes"

    id = Column(
        String(36),
        primary_key=True,
        index=True,
        default=lambda: str(uuid.uuid4()),
    )

    name = Column(String(50), nullable=False)  # CGST, SGST, IGST, GST etc
    rate = Column(DECIMAL(5, 2), nullable=False)  # percentage value
    is_active = Column(Boolean, default=True)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), onupdate=func.now())
    added_by = Column(String(36), nullable=True)
    updated_by = Column(String(36), nullable=True)

    rules = relationship(
        "TaxRule",
        back_populates="tax",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class TaxRule(Base):
    __tablename__ = "tax_rules"

    id = Column(
        String(36),
        primary_key=True,
        index=True,
        default=lambda: str(uuid.uuid4()),
    )

    tax_id = Column(
        String(36),
        ForeignKey("taxes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    country = Column(String(10), nullable=True)  # IN
    state = Column(String(10), nullable=True)  # KA, MH

    category_id = Column(String(36), nullable=True, index=True)
    product_identifier = Column(String(36), nullable=True, index=True)
    brand_id = Column(String(36), nullable=True, index=True)

    is_active = Column(Boolean, default=True)

    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), onupdate=func.now())
    added_by = Column(String(36), nullable=True)
    updated_by = Column(String(36), nullable=True)
    tax = relationship(
        "Tax",
        back_populates="rules",
        lazy="selectin",
    )
