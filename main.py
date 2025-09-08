from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from app.api.sales import router as sales_router
from app.database import engine, Base
import uvicorn

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MiniWorks Dashboard",
    description="3D Printer Business Management System",
    version="1.0.0"
)

# Include API routers
app.include_router(sales_router, prefix="/api")

# Static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
        <head>
            <title>MiniWorks Dashboard</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .nav { margin: 20px 0; }
                .nav a { margin-right: 20px; text-decoration: none; color: #007bff; }
            </style>
        </head>
        <body>
            <h1>3D Printer Business Management</h1>
            <p>Sales • Inventory • Filament • Cost Analysis</p>
            
            <div class="nav">
                <a href="/docs">API Documentation</a>
                <a href="/sales">Sales Dashboard</a>
            </div>
        </body>
    </html>
    """

@app.get("/sales", response_class=HTMLResponse)
async def sales_dashboard():
    return """
    <html>
        <head>
            <title>Sales Dashboard - MiniWorks</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .form-group { margin: 15px 0; }
                label { display: block; margin-bottom: 5px; }
                input, select, textarea { width: 300px; padding: 8px; }
                button { padding: 10px 20px; background: #007bff; color: white; border: none; cursor: pointer; }
                .sales-list { margin-top: 30px; }
            </style>
        </head>
        <body>
            <h1>Sales Dashboard</h1>
            <a href="/">← Ana Sayfa</a>
            
            <h2>Yeni Satış Kaydı</h2>
            <form id="salesForm">
                <div class="form-group">
                    <label>Müşteri Adı:</label>
                    <input type="text" id="customerName" required>
                </div>
                <div class="form-group">
                    <label>Ürün Adı:</label>
                    <input type="text" id="productName" required>
                </div>
                <div class="form-group">
                    <label>Adet:</label>
                    <input type="number" id="quantity" value="1" min="1">
                </div>
                <div class="form-group">
                    <label>Birim Fiyat:</label>
                    <input type="number" id="unitPrice" step="0.01" required>
                </div>
                <div class="form-group">
                    <label>Filament Türü:</label>
                    <input type="text" id="filamentType">
                </div>
                <div class="form-group">
                    <label>Notlar:</label>
                    <textarea id="notes"></textarea>
                </div>
                <button type="submit">Kaydet</button>
            </form>
            
            <div class="sales-list">
                <h2>Satış Kayıtları</h2>
                <div id="salesList">Yükleniyor...</div>
            </div>
            
            <script>
                // Form submit
                document.getElementById('salesForm').addEventListener('submit', async (e) => {
                    e.preventDefault();
                    
                    const data = {
                        customer_name: document.getElementById('customerName').value,
                        product_name: document.getElementById('productName').value,
                        quantity: parseInt(document.getElementById('quantity').value),
                        unit_price: parseFloat(document.getElementById('unitPrice').value),
                        filament_type: document.getElementById('filamentType').value || null,
                        notes: document.getElementById('notes').value || null
                    };
                    
                    try {
                        const response = await fetch('/api/sales/', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify(data)
                        });
                        
                        if (response.ok) {
                            alert('Satış kaydı oluşturuldu!');
                            document.getElementById('salesForm').reset();
                            loadSales();
                        } else {
                            alert('Hata oluştu!');
                        }
                    } catch (error) {
                        alert('Bağlantı hatası!');
                    }
                });
                
                // Load sales
                async function loadSales() {
                    try {
                        const response = await fetch('/api/sales/');
                        const sales = await response.json();
                        
                        const html = sales.map(sale => 
                            `<div style="border: 1px solid #ddd; padding: 10px; margin: 10px 0;">
                                <strong>${sale.customer_name}</strong> - ${sale.product_name}<br>
                                Adet: ${sale.quantity}, Fiyat: ₺${sale.final_price}<br>
                                Durum: ${sale.status}, Tarih: ${new Date(sale.order_date).toLocaleDateString('tr-TR')}
                            </div>`
                        ).join('');
                        
                        document.getElementById('salesList').innerHTML = html || 'Henüz satış kaydı yok.';
                    } catch (error) {
                        document.getElementById('salesList').innerHTML = 'Veriler yüklenemedi.';
                    }
                }
                
                // Load sales on page load
                loadSales();
            </script>
        </body>
    </html>
    """

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)