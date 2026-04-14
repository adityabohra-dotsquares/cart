# shopper-beats-cart/models/promotion_usage.py
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base


class PromotionUsage(Base):
    __tablename__ = "promotion_usage"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Promotion Info
    promotion_id = Column(String(36), ForeignKey("item_promotions.id"), nullable=False)
    promotion_name = Column(String(255), nullable=False)
    
    # User & Product Info
    user_id = Column(String(36), nullable=True, index=True)  # Null for guest users
    product_id = Column(String(36), nullable=False, index=True)
    variant_id = Column(String(36), nullable=True, index=True)
    
    # Order Info
    cart_id = Column(String(36), ForeignKey("carts.id"), nullable=True)
    cart_item_id = Column(String(36), ForeignKey("cart_items.id"), nullable=True)
    order_id = Column(String(36), nullable=True, index=True)
    
    # Amounts
    # quantity = Column(Integer, default=1)
    # unit_price = Column(DECIMAL(12, 2), nullable=False)
    # discount_per_unit = Column(DECIMAL(12, 2), nullable=False)
    # total_discount = Column(DECIMAL(12, 2), nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    applied_at = Column(DateTime(timezone=True), server_default=func.now())
    order_placed_at = Column(DateTime(timezone=True), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    promotion = relationship("ItemPromotion")
    cart = relationship("Cart")
    cart_item = relationship("CartItem")
    
    def __repr__(self):
        return f"<PromotionUsage(promotion={self.promotion_name}, product={self.product_id}, discount={self.total_discount})>"