from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class OrderStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class PaymentStatus(str, Enum):
    PAID = "paid"
    UNPAID = "unpaid"
    PARTIAL = "partial"

class PaymentMethod(str, Enum):
    CASH = "cash"
    CARD = "card"
    TRANSFER = "transfer"

class SaleBase(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=255)
    customer_email: Optional[str] = Field(None, max_length=255)
    customer_phone: Optional[str] = Field(None, max_length=50)
    
    product_name: str = Field(..., min_length=1, max_length=255)
    product_description: Optional[str] = None
    quantity: int = Field(default=1, gt=0)
    
    unit_price: float = Field(..., gt=0)
    discount_amount: float = Field(default=0.0, ge=0)
    
    material_cost: float = Field(default=0.0, ge=0)
    labor_cost: float = Field(default=0.0, ge=0)
    other_costs: float = Field(default=0.0, ge=0)
    
    print_time_hours: Optional[float] = Field(None, ge=0)
    filament_type: Optional[str] = Field(None, max_length=100)
    filament_color: Optional[str] = Field(None, max_length=50)
    filament_weight_grams: Optional[float] = Field(None, ge=0)
    
    status: OrderStatus = OrderStatus.PENDING
    payment_status: PaymentStatus = PaymentStatus.UNPAID
    payment_method: Optional[PaymentMethod] = None
    
    delivery_date: Optional[datetime] = None
    notes: Optional[str] = None

class SaleCreate(SaleBase):
    pass

class SaleUpdate(BaseModel):
    customer_name: Optional[str] = Field(None, min_length=1, max_length=255)
    customer_email: Optional[str] = Field(None, max_length=255)
    customer_phone: Optional[str] = Field(None, max_length=50)
    
    product_name: Optional[str] = Field(None, min_length=1, max_length=255)
    product_description: Optional[str] = None
    quantity: Optional[int] = Field(None, gt=0)
    
    unit_price: Optional[float] = Field(None, gt=0)
    discount_amount: Optional[float] = Field(None, ge=0)
    
    material_cost: Optional[float] = Field(None, ge=0)
    labor_cost: Optional[float] = Field(None, ge=0)
    other_costs: Optional[float] = Field(None, ge=0)
    
    print_time_hours: Optional[float] = Field(None, ge=0)
    filament_type: Optional[str] = Field(None, max_length=100)
    filament_color: Optional[str] = Field(None, max_length=50)
    filament_weight_grams: Optional[float] = Field(None, ge=0)
    
    status: Optional[OrderStatus] = None
    payment_status: Optional[PaymentStatus] = None
    payment_method: Optional[PaymentMethod] = None
    
    delivery_date: Optional[datetime] = None
    completed_date: Optional[datetime] = None
    notes: Optional[str] = None

class SaleResponse(SaleBase):
    id: int
    total_price: float
    final_price: float
    total_cost: float
    profit: float
    order_date: datetime
    completed_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True

class SaleStats(BaseModel):
    total_sales: int
    total_revenue: float
    total_profit: float
    average_order_value: float
    pending_orders: int
    completed_orders: int