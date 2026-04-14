# models/cart.py
import uuid
from sqlalchemy import Column, Integer, String, ForeignKey, CheckConstraint, JSON, DateTime, DECIMAL, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Cart(Base):
   __tablename__ = "carts"


   id = Column(String(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
   user_id = Column(String(36), index=True, nullable=True)
   session_token = Column(String(64), index=True, nullable=True, unique=True)
  
   # Price Fields
   items_total = Column(DECIMAL(12, 2), default=0.0)  # Sum of all items before discounts
   items_discount = Column(DECIMAL(12, 2), default=0.0)  # Total discount from promotions
   subtotal = Column(DECIMAL(12, 2), default=0.0)  # items_total - items_discount
   coupon_discount = Column(DECIMAL(12, 2), default=0.0)  # Discount from coupon
   shipping = Column(DECIMAL(12, 2), default=0.0)
   postcode = Column(String(10), nullable=True)
   tax = Column(DECIMAL(12, 2), default=0.0)
   total_price = Column(DECIMAL(12, 2), default=0.0)  # Final payable amount
  
   # Discount Status
   has_promotions = Column(Boolean, default=False)
   has_coupon = Column(Boolean, default=False)
   applied_coupon_code = Column(String(50), nullable=True)
   
   coupon_usage_id = Column(String(36), nullable=True, index=True)
   # Timestamps
   created_at = Column(DateTime(timezone=True), server_default=func.now())
   updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(),)



   __table_args__ = (
       CheckConstraint(
           "(user_id IS NOT NULL AND session_token IS NULL) OR (user_id IS NULL AND session_token IS NOT NULL)",
           name="check_user_or_session_only",
       ),
   )

   items = relationship(
       "CartItem", back_populates="cart", cascade="all, delete-orphan", lazy="selectin"
   )
  
   # Helper Methods
   def calculate_totals(self):
       """Calculate all totals based on items and applied discounts"""
       # This will be implemented in service layer
       pass


class CartItem(Base):
   __tablename__ = "cart_items"


   id = Column(String(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
   cart_id = Column(String(36), ForeignKey("carts.id", ondelete="CASCADE"))
   product_id = Column(String(36), index=True)
   variant_id = Column(String(36), index=True, nullable=True)
   quantity = Column(Integer, default=1)
  
   # Price Fields
   unit_price = Column(DECIMAL(12, 2))  # Original price per unit
   original_price = Column(DECIMAL(12, 2))  # unit_price * quantity
   discount_per_unit = Column(DECIMAL(12, 2), default=0.0)  # Discount per unit
   discounted_unit_price = Column(DECIMAL(12, 2))  # unit_price - discount_per_unit
   final_price = Column(DECIMAL(12, 2))  # discounted_unit_price * quantity
  
   # Promotion Info
   applied_promotion_id = Column(String(36), nullable=True)
   applied_promotion_name = Column(String(255), nullable=True)
   promotion_discount = Column(DECIMAL(12, 2), default=0.0)  # Total discount on this item
  
   variant_attributes = Column(JSON, nullable=True)
   images = Column(JSON, nullable=True)
   tags = Column(JSON, nullable=True)
   cost_price_snapshot = Column(DECIMAL(12, 2), nullable=True)
   rrp_price_snapshot = Column(DECIMAL(12, 2), nullable=True)
   product_name = Column(String(255))
   available_stock = Column(Integer, nullable=True)
   shipping_cost = Column(DECIMAL(12, 2), default=0.0)
   is_shippable = Column(Boolean, default=True)
   is_active = Column(Boolean, default=True)
   sku = Column(String(100), index=True)
   unique_code = Column(String(100), index=True, nullable=True)
   vendor_id = Column(String(36), index=True, nullable=True)
   handling_time_days = Column(Integer, nullable=True)
   ean_code = Column(String(100), index=True, nullable=True)
   ships_from_location = Column(String(255), nullable=True)

   created_at = Column(DateTime(timezone=True), server_default=func.now())
   updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(),)

   cart = relationship("Cart", back_populates="items")