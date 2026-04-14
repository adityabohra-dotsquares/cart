# models/order_coupon.py
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, DECIMAL, Boolean, Enum, JSON
from sqlalchemy.sql import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database import Base
import enum
from models.coupon_usage import CouponUsage, CouponUsageStatus


# Define DiscountType enum here (don't import from item_promotion)
class DiscountType(str, enum.Enum):
    PERCENTAGE = "percentage"
    FIXED = "fixed"


class OrderCoupon(Base):
    __tablename__ = "order_coupons"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Coupon Info
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(String(500), nullable=True)
    
    # Discount Configuration
    discount_type = Column(Enum(DiscountType), nullable=False)
    discount_value = Column(DECIMAL(10, 2), nullable=False)
    max_discount_amount = Column(DECIMAL(12, 2), nullable=True)  # Cap for percentage discounts
    
    # Eligibility Conditions
    min_order_value = Column(DECIMAL(12, 2), nullable=True)
    applicable_categories = Column(JSON, nullable=True)  # List of category IDs
    applicable_brands     = Column(JSON, nullable=True)  # List of brand IDs
    applicable_products   = Column(JSON, nullable=True)  # List of product IDs (inclusion)
    excluded_products     = Column(JSON, nullable=True)  # List of product IDs (exclusion)
    
    # Validity
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    
    # Usage Limits
    usage_limit = Column(Integer, nullable=True)  # Total redemptions
    per_user_limit = Column(Integer, nullable=True, default=1)
    times_used = Column(Integer, default=0)
    
    # NEW FIELDS FOR TRACKING
    current_reservations = Column(Integer, default=0)  # Currently reserved in carts
    total_redemptions = Column(Integer, default=0)     # Total successful usages
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Audit
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(String(36), nullable=True)
    updated_by = Column(String(36), nullable=True)
    
    def __repr__(self):
        return f"<OrderCoupon(code={self.code}, discount={self.discount_value}{'%' if self.discount_type == DiscountType.PERCENTAGE else '₹'})>"
    
    @property
    def is_valid(self) -> bool:
        """Check if coupon is currently valid"""
        now = datetime.now()
        return (
            self.is_active and
            self.start_date <= now <= self.end_date and
            (self.usage_limit is None or (self.times_used + self.current_reservations) < self.usage_limit)
        )
    
    def calculate_discount(self, cart_total: float) -> float:
        """Calculate discount amount for given cart total"""
        if not self.is_valid:
            return 0.0
        
        if self.min_order_value and cart_total < float(self.min_order_value):
            return 0.0
        
        if self.discount_type == DiscountType.PERCENTAGE:
            discount = cart_total * (float(self.discount_value) / 100)
            if self.max_discount_amount:
                discount = min(discount, float(self.max_discount_amount))
        else:  # FIXED
            discount = float(self.discount_value)
            discount = min(discount, cart_total)  # Can't discount more than cart total
        
        return round(discount, 2)
    
    async def can_be_used_by_user(self, user_id: str, db: AsyncSession) -> bool:
        """Check if user can use this coupon again (respecting per_user_limit)"""
        
        if self.per_user_limit:
            # Count how many times user has used this coupon (USED or APPLIED status)
            query = select(func.count(CouponUsage.id)).where(
                CouponUsage.user_id == user_id,
                CouponUsage.coupon_id == self.id,
                CouponUsage.status.in_([CouponUsageStatus.USED, CouponUsageStatus.APPLIED])
            )
            result = await db.execute(query)
            user_usage_count = result.scalar() or 0
            
            return user_usage_count < self.per_user_limit
        
        return True
    
    def get_remaining_uses(self) -> int:
        """Get remaining number of times this coupon can be used"""
        if self.usage_limit:
            # Consider both used and currently reserved coupons
            total_used = self.times_used + self.current_reservations
            remaining = self.usage_limit - total_used
            return max(0, remaining)
        return float('inf')  # Unlimited
    
    def is_expired(self) -> bool:
        """Check if coupon has expired"""
        return datetime.now() > self.end_date
    
    def is_not_yet_active(self) -> bool:
        """Check if coupon is not yet active"""
        return datetime.now() < self.start_date
    
    def get_status(self) -> str:
        """Get current status of coupon"""
        if not self.is_active:
            return "inactive"
        elif self.is_expired():
            return "expired"
        elif self.is_not_yet_active():
            return "pending"
        elif self.usage_limit and (self.times_used + self.current_reservations) >= self.usage_limit:
            return "limit_reached"
        else:
            return "active"