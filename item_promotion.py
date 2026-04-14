# models/item_promotion.py
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, DECIMAL, Boolean, Enum, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base
import enum

class DiscountType(str, enum.Enum):
   PERCENTAGE = "percentage"
   FIXED = "fixed"


class ItemPromotion(Base):
   __tablename__ = "item_promotions"

   id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

   # Promotion Info
   name = Column(String(255), nullable=False)
   description = Column(String(500), nullable=True)

   # Discount Configuration
   discount_type = Column(Enum(DiscountType), nullable=False)
   discount_value = Column(DECIMAL(10, 2), nullable=False)

   # Eligibility — lists of IDs this promotion applies to.
   # If all three are empty/None the promotion applies to ALL products.
   applicable_products   = Column(JSON, nullable=True)   # List of specific product IDs
   applicable_categories = Column(JSON, nullable=True)   # List of category IDs
   applicable_brands     = Column(JSON, nullable=True)   # List of brand IDs

   # Conditions
   min_quantity = Column(Integer, default=1)
   max_quantity = Column(Integer, nullable=True)
   min_order_value = Column(DECIMAL(12, 2), nullable=True)
  
   # Validity
   start_date = Column(DateTime, nullable=False)
   end_date = Column(DateTime, nullable=False)
  
   # Usage Limits
   usage_limit = Column(Integer, nullable=True)  # Total usage across all users
   per_user_limit = Column(Integer, nullable=True, default=1)
   times_used = Column(Integer, default=0)
  
   # Status
   is_active = Column(Boolean, default=True)
   priority = Column(Integer, default=1)  # Higher priority = applied first

   is_deleted = Column(Boolean, default=False, index=True)
   deleted_at = Column(DateTime(timezone=True), nullable=True)
   deleted_by = Column(String(36), nullable=True)
  
   # Audit
   created_at = Column(DateTime(timezone=True), server_default=func.now())
   updated_at = Column(DateTime(timezone=True), onupdate=func.now())
   created_by = Column(String(36), nullable=True)
   updated_by = Column(String(36), nullable=True)
  
   def __repr__(self):
       return f"<ItemPromotion(name={self.name}, discount={self.discount_value}{'%' if self.discount_type == DiscountType.PERCENTAGE else '$'})>"
  
   @property
   def is_valid(self) -> bool:
       """Check if promotion is currently valid"""
       now = datetime.now()
       return (
           self.is_active and
           self.start_date <= now <= self.end_date and
           (self.usage_limit is None or self.times_used < self.usage_limit)
       )
