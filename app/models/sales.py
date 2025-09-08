from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from datetime import datetime
from app.database import Base

class Sale(Base):
    __tablename__ = "sales"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(255), nullable=False)
    customer_email = Column(String(255), nullable=True)
    customer_phone = Column(String(50), nullable=True)
    
    # Ürün bilgileri
    product_name = Column(String(255), nullable=False)
    product_description = Column(Text, nullable=True)
    quantity = Column(Integer, default=1)
    
    # Fiyat bilgileri
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    discount_amount = Column(Float, default=0.0)
    final_price = Column(Float, nullable=False)
    
    # Maliyet bilgileri
    material_cost = Column(Float, default=0.0)
    labor_cost = Column(Float, default=0.0)
    other_costs = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)
    profit = Column(Float, default=0.0)
    
    # Üretim bilgileri
    print_time_hours = Column(Float, nullable=True)
    filament_type = Column(String(100), nullable=True)
    filament_color = Column(String(50), nullable=True)
    filament_weight_grams = Column(Float, nullable=True)
    
    # Sipariş durumu
    status = Column(String(50), default="pending")  # pending, in_progress, completed, cancelled
    payment_status = Column(String(50), default="unpaid")  # paid, unpaid, partial
    payment_method = Column(String(50), nullable=True)  # cash, card, transfer
    
    # Tarihler
    order_date = Column(DateTime, default=datetime.utcnow)
    delivery_date = Column(DateTime, nullable=True)
    completed_date = Column(DateTime, nullable=True)
    
    # Notlar
    notes = Column(Text, nullable=True)
    
    # Sistem bilgileri
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)