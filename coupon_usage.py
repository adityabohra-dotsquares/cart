# shopper-beats-cart/models/coupon_usage.py
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base
import enum


class CouponUsageStatus(str, enum.Enum):
    RESERVED = "reserved"      # Coupon reserved (in cart)
    APPLIED = "applied"        # Applied to order (before payment)
    USED = "used"              # Payment successful, coupon used
    CANCELLED = "cancelled"    # Order cancelled
    EXPIRED = "expired"        # Reservation expired


class CouponUsage(Base):
    __tablename__ = "coupon_usage"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Coupon Info
    coupon_id = Column(String(36), ForeignKey("order_coupons.id"), nullable=False)
    coupon_code = Column(String(50), nullable=False, index=True)
    
    # User Info
    user_id = Column(String(36), nullable=False, index=True)
    
    # Order Info
    cart_id = Column(String(36), ForeignKey("carts.id"), nullable=True)
    order_id = Column(String(36), nullable=True, index=True)
    payment_id = Column(String(36), nullable=True, index=True)
    
    # Amounts
    # base_amount = Column(DECIMAL(12, 2), nullable=False)
    # discount_amount = Column(DECIMAL(12, 2), nullable=False)
    # final_amount = Column(DECIMAL(12, 2), nullable=False)
    # currency = Column(String(3), default="USD")
    
    # Status Tracking
    status = Column(Enum(CouponUsageStatus), default=CouponUsageStatus.RESERVED)
    is_active = Column(Boolean, default=True)
    
    # Reservation expiry (for cart)
    reserved_at = Column(DateTime(timezone=True), nullable=True)
    reserved_until = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    applied_at = Column(DateTime(timezone=True), nullable=True)
    used_at = Column(DateTime(timezone=True), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    coupon = relationship("OrderCoupon")
    cart = relationship("Cart")
    
    def __repr__(self):
        return f"<CouponUsage(coupon={self.coupon_code}, user={self.user_id}, status={self.status})>"