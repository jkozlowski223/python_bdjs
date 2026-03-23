import uvicorn
import yaml
import os
from pathlib import Path

from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse

app = FastAPI()

YAML_FILE = Path(__file__).parent / "products.yaml"

def load_data():
    """Ładuje dane z pliku YAML"""
    if YAML_FILE.exists():
        with open(YAML_FILE, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
            return data if data else {}
    return {}

def save_data(data):
    """Zapisuje dane do pliku YAML"""
    with open(YAML_FILE, 'w', encoding='utf-8') as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

data = load_data()


def get_html(category_filter=None):
    """Generuje HTML stronę z listą produktów"""
    items_html = ""
    
    if category_filter:
        if category_filter in data:
            items_html = f"<h3>{category_filter}</h3>\n<ul>\n"
            for product in data[category_filter]:
                items_html += f"<li>{product}</li>\n"
            items_html += "</ul>\n"
            items_html += '<a href="/">← Powrót do listy wszystkich produktów</a><br><br>'
        else:
            items_html = f"<p>Kategoria '{category_filter}' nie została znaleziona.</p>\n"
            items_html += '<a href="/">← Powrót do listy wszystkich produktów</a><br><br>'
    else:
        for category, products in data.items():
            items_html += f"<h3>{category}</h3>\n<ul>\n"
            for product in products:
                items_html += f"<li>{product}</li>\n"
            items_html += f'</ul>\n<a href="/category/{category}">Zobacz tylko {category}</a><br><br>\n'
    
    items_html += '<a href="/add_product" style="background-color: #0066cc; color: white; padding: 10px 20px; border-radius: 5px; text-decoration: none; display: inline-block;">+ Dodaj produkt</a>'
    
    output = f"""
    <html>
    <head>
        <title>Produkty</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h2 {{ color: #333; }}
            h3 {{ color: #666; margin-top: 20px; }}
            ul {{ margin: 10px 0; }}
            li {{ margin: 5px 0; }}
            a {{ color: #0066cc; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
        </style>
    </head>
    <body>
    <h2>Produkty</h2>
    {items_html}
    </body>
    </html>
    """
    return output


@app.get("/", response_class=HTMLResponse)
def index():
    return get_html()

@app.get("/category/{category}", response_class=HTMLResponse)
def category(category: str):
    return get_html(category_filter=category)

@app.get("/add_product", response_class=HTMLResponse)
def add_product_form():
    """Wyświetla formularz do dodania nowego produktu"""
    categories = list(data.keys())
    categories_options = "\n".join([f'<option value="{cat}">{cat}</option>' for cat in categories])
    
    html = f"""
    <html>
    <head>
        <title>Dodaj produkt</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            form {{ max-width: 400px; }}
            label {{ display: block; margin-top: 15px; font-weight: bold; }}
            input, select {{ width: 100%; padding: 8px; margin-top: 5px; box-sizing: border-box; }}
            button {{ background-color: #0066cc; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; margin-top: 20px; }}
            button:hover {{ background-color: #0052a3; }}
            a {{ color: #0066cc; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
        </style>
    </head>
    <body>
    <h2>Dodaj nowy produkt</h2>
    <form method="post" action="/add_product">
        <label for="category">Kategoria:</label>
        <select id="category" name="category" required>
            <option value="">-- Wybierz kategorię --</option>
            {categories_options}
            <option value="__new__">+ Nowa kategoria</option>
        </select>
        
        <label for="new_category">Nowa kategoria (jeśli wybrałeś wyżej):</label>
        <input type="text" id="new_category" name="new_category" placeholder="Nazwa nowej kategorii">
        
        <label for="product_name">Nazwa produktu:</label>
        <input type="text" id="product_name" name="product_name" placeholder="Np. iPhone 15" required>
        
        <button type="submit">Dodaj produkt</button>
        <a href="/">← Powrót do listy produktów</a>
    </form>
    </body>
    </html>
    """
    return html


@app.post("/add_product", response_class=HTMLResponse)
def add_product(category: str = Form(...), new_category: str = Form(default=""), product_name: str = Form(...)):
    """Przetwarza formularz dodawania produktu"""
    global data
    
    data = load_data()
    
    if category == "__new__":
        if not new_category.strip():
            error_html = """
            <html>
            <head><title>Błąd</title></head>
            <body>
            <h2>Błąd!</h2>
            <p>Musisz wpisać nazwę nowej kategorii lub wybrać istniejącą.</p>
            <a href="/add_product">← Spróbuj ponownie</a>
            </body>
            </html>
            """
            return error_html
        final_category = new_category.strip()
    else:
        final_category = category
    
    if not product_name.strip():
        error_html = """
        <html>
        <head><title>Błąd</title></head>
        <body>
        <h2>Błąd!</h2>
        <p>Musisz wpisać nazwę produktu.</p>
        <a href="/add_product">← Spróbuj ponownie</a>
        </body>
        </html>
        """
        return error_html
    
    if final_category not in data:
        data[final_category] = []
    
    if product_name.strip() not in data[final_category]:
        data[final_category].append(product_name.strip())
        save_data(data)
    
    success_html = f"""
    <html>
    <head><title>Sukces!</title></head>
    <body>
    <h2>✓ Produkt dodany!</h2>
    <p>Produkt '<strong>{product_name.strip()}</strong>' został dodany do kategorii '<strong>{final_category}</strong>'.</p>
    <br>
    <a href="/">← Powrót do listy produktów</a><br>
    <a href="/add_product">+ Dodaj następny produkt</a>
    </body>
    </html>
    """
    return success_html

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

