from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from app.models.sales import Sale
from app.schemas.sales import SaleCreate, SaleUpdate, SaleStats
from typing import List, Optional
from datetime import datetime, date

class SalesService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_sale(self, sale_data: SaleCreate) -> Sale:
        # Toplam fiyat hesaplama
        total_price = sale_data.unit_price * sale_data.quantity
        final_price = total_price - sale_data.discount_amount
        
        # Toplam maliyet hesaplama
        total_cost = sale_data.material_cost + sale_data.labor_cost + sale_data.other_costs
        
        # Kar hesaplama
        profit = final_price - total_cost
        
        db_sale = Sale(
            **sale_data.model_dump(),
            total_price=total_price,
            final_price=final_price,
            total_cost=total_cost,
            profit=profit
        )
        
        self.db.add(db_sale)
        self.db.commit()
        self.db.refresh(db_sale)
        return db_sale
    
    def get_sale(self, sale_id: int) -> Optional[Sale]:
        return self.db.query(Sale).filter(Sale.id == sale_id, Sale.is_active == True).first()
    
    def get_sales(self, skip: int = 0, limit: int = 100, status: Optional[str] = None) -> List[Sale]:
        query = self.db.query(Sale).filter(Sale.is_active == True)
        
        if status:
            query = query.filter(Sale.status == status)
        
        return query.order_by(desc(Sale.created_at)).offset(skip).limit(limit).all()
    
    def update_sale(self, sale_id: int, sale_update: SaleUpdate) -> Optional[Sale]:
        db_sale = self.get_sale(sale_id)
        if not db_sale:
            return None
        
        update_data = sale_update.model_dump(exclude_unset=True)
        
        # Fiyat hesaplamaları güncelle
        if any(key in update_data for key in ['unit_price', 'quantity', 'discount_amount']):
            unit_price = update_data.get('unit_price', db_sale.unit_price)
            quantity = update_data.get('quantity', db_sale.quantity)
            discount = update_data.get('discount_amount', db_sale.discount_amount)
            
            total_price = unit_price * quantity
            final_price = total_price - discount
            
            update_data['total_price'] = total_price
            update_data['final_price'] = final_price
        
        # Maliyet hesaplamaları güncelle
        if any(key in update_data for key in ['material_cost', 'labor_cost', 'other_costs']):
            material_cost = update_data.get('material_cost', db_sale.material_cost)
            labor_cost = update_data.get('labor_cost', db_sale.labor_cost)
            other_costs = update_data.get('other_costs', db_sale.other_costs)
            
            total_cost = material_cost + labor_cost + other_costs
            final_price = update_data.get('final_price', db_sale.final_price)
            profit = final_price - total_cost
            
            update_data['total_cost'] = total_cost
            update_data['profit'] = profit
        
        # Tamamlanma tarihini otomatik ayarla
        if update_data.get('status') == 'completed' and not db_sale.completed_date:
            update_data['completed_date'] = datetime.utcnow()
        
        update_data['updated_at'] = datetime.utcnow()
        
        for key, value in update_data.items():
            setattr(db_sale, key, value)
        
        self.db.commit()
        self.db.refresh(db_sale)
        return db_sale
    
    def delete_sale(self, sale_id: int) -> bool:
        db_sale = self.get_sale(sale_id)
        if not db_sale:
            return False
        
        db_sale.is_active = False
        db_sale.updated_at = datetime.utcnow()
        self.db.commit()
        return True
    
    def get_sales_stats(self) -> SaleStats:
        active_sales = self.db.query(Sale).filter(Sale.is_active == True)
        
        total_sales = active_sales.count()
        total_revenue = active_sales.with_entities(func.sum(Sale.final_price)).scalar() or 0
        total_profit = active_sales.with_entities(func.sum(Sale.profit)).scalar() or 0
        average_order_value = total_revenue / total_sales if total_sales > 0 else 0
        
        pending_orders = active_sales.filter(Sale.status == 'pending').count()
        completed_orders = active_sales.filter(Sale.status == 'completed').count()
        
        return SaleStats(
            total_sales=total_sales,
            total_revenue=total_revenue,
            total_profit=total_profit,
            average_order_value=average_order_value,
            pending_orders=pending_orders,
            completed_orders=completed_orders
        )
    
    def search_sales(self, query: str, skip: int = 0, limit: int = 100) -> List[Sale]:
        return self.db.query(Sale).filter(
            Sale.is_active == True,
            (Sale.customer_name.ilike(f"%{query}%") | 
             Sale.product_name.ilike(f"%{query}%") |
             Sale.notes.ilike(f"%{query}%"))
        ).order_by(desc(Sale.created_at)).offset(skip).limit(limit).all()