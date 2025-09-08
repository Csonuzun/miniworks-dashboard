from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.services.sales import SalesService
from app.schemas.sales import SaleCreate, SaleUpdate, SaleResponse, SaleStats

router = APIRouter(prefix="/sales", tags=["sales"])

@router.post("/", response_model=SaleResponse)
def create_sale(sale: SaleCreate, db: Session = Depends(get_db)):
    """Yeni satış kaydı oluştur"""
    sales_service = SalesService(db)
    return sales_service.create_sale(sale)

@router.get("/{sale_id}", response_model=SaleResponse)
def get_sale(sale_id: int, db: Session = Depends(get_db)):
    """Belirli bir satış kaydını getir"""
    sales_service = SalesService(db)
    sale = sales_service.get_sale(sale_id)
    if not sale:
        raise HTTPException(status_code=404, detail="Satış kaydı bulunamadı")
    return sale

@router.get("/", response_model=List[SaleResponse])
def get_sales(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Tüm satış kayıtlarını listele"""
    sales_service = SalesService(db)
    return sales_service.get_sales(skip=skip, limit=limit, status=status)

@router.put("/{sale_id}", response_model=SaleResponse)
def update_sale(sale_id: int, sale_update: SaleUpdate, db: Session = Depends(get_db)):
    """Satış kaydını güncelle"""
    sales_service = SalesService(db)
    updated_sale = sales_service.update_sale(sale_id, sale_update)
    if not updated_sale:
        raise HTTPException(status_code=404, detail="Satış kaydı bulunamadı")
    return updated_sale

@router.delete("/{sale_id}")
def delete_sale(sale_id: int, db: Session = Depends(get_db)):
    """Satış kaydını sil"""
    sales_service = SalesService(db)
    success = sales_service.delete_sale(sale_id)
    if not success:
        raise HTTPException(status_code=404, detail="Satış kaydı bulunamadı")
    return {"message": "Satış kaydı başarıyla silindi"}

@router.get("/stats/overview", response_model=SaleStats)
def get_sales_stats(db: Session = Depends(get_db)):
    """Satış istatistiklerini getir"""
    sales_service = SalesService(db)
    return sales_service.get_sales_stats()

@router.get("/search/", response_model=List[SaleResponse])
def search_sales(
    q: str = Query(..., min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Satış kayıtlarında arama yap"""
    sales_service = SalesService(db)
    return sales_service.search_sales(q, skip=skip, limit=limit)