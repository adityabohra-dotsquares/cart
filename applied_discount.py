# models/applied_discount.py
import uuid
from sqlalchemy import Column, String, DateTime, DECIMAL, Boolean, Enum, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base
import enum
from models.item_promotion import DiscountType


class DiscountAppliedOn(str, enum.Enum):
   ITEM = "item"
   ORDER = "order"


class AppliedDiscount(Base):
   __tablename__ = "applied_discounts"
  
   id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
  
   # What is this discount applied to?
   cart_id = Column(String(36), ForeignKey("carts.id", ondelete="CASCADE"), nullable=False)
   applied_on = Column(Enum(DiscountAppliedOn), nullable=False)  # ITEM or ORDER
  
   # Item-level discounts (if applied_on = ITEM)
   cart_item_id = Column(String(36), ForeignKey("cart_items.id", ondelete="CASCADE"), nullable=True)
  
   # Which promotion/coupon was applied?
   promotion_id = Column(String(36), ForeignKey("item_promotions.id"), nullable=True)
   coupon_id = Column(String(36), ForeignKey("order_coupons.id"), nullable=True)
   coupon_code = Column(String(50), nullable=True)  # For quick reference
  
   # Discount Details
   discount_type = Column(Enum(DiscountType), nullable=False)
   discount_value = Column(DECIMAL(10, 2), nullable=False)  # Percentage or fixed amount
   discount_amount = Column(DECIMAL(12, 2), nullable=False)  
   original_price = Column(DECIMAL(12, 2), nullable=False)
   discounted_price = Column(DECIMAL(12, 2), nullable=False)
   
   coupon_usage_id = Column(String(36), nullable=True, index=True)
  
   # Audit
   applied_at = Column(DateTime(timezone=True), server_default=func.now())
   removed_at = Column(DateTime(timezone=True), nullable=True)
   is_active = Column(Boolean, default=True)
  
   # Relationships
   cart = relationship("Cart", backref="applied_discounts")
   cart_item = relationship("CartItem", backref="applied_discounts")
   promotion = relationship("ItemPromotion")
   coupon = relationship("OrderCoupon")
  
   def __repr__(self):
       return f"<AppliedDiscount({self.applied_on}: {self.discount_amount} off)>"