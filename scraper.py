import re
import sqlite3
from datetime import datetime
from urllib.parse import urlparse
import requests

# ==========================================================
# AQUÍ AGREGAS NUEVAS TIENDAS (solo copia y pega un bloque)
# ==========================================================
TIENDAS = [
    {
        "nombre": "Café Señor K",
        "url": "https://cafesenork.com/collections/cafe-bolsa",
    },
    {
        "nombre": "El Galgo Café",
        "url": "https://www.elgalgocafe.cl/collections/granos-clasicos",
    },
    {
        "nombre": "El Galgo Café",
        "url": "https://www.elgalgocafe.cl/collections/granos-selectos",
    },
    {
        "nombre": "El Galgo Café",
        "url": "https://www.elgalgocafe.cl/collections/granos-exoticos",
    },
]


def obtener_gramos(variante, titulo_producto):
    """Primero busca el peso real en el texto (ej: 250 grs, 1 kg); si no sale, usa el peso de Shopify."""
    texto = f"{variante.get('title', '')} {titulo_producto}".lower()

    match_kg = re.search(r"(\d+(?:[.,]\d+)?)\s*k(?:ilos|ilo|gs|g)\b", texto)
    if match_kg:
        return int(float(match_kg.group(1).replace(",", ".")) * 1000)

    match_g = re.search(r"(\d+)\s*(?:gramos|grs|gr|g)\b", texto)
    if match_g:
        return int(match_g.group(1))

    gramos = variante.get("grams", 0)
    return int(gramos) if gramos and gramos > 0 else 0


def obtener_imagen(producto, variante):
    """Busca la foto en la variante o en el producto y asegura que tenga https://"""
    url = ""

    feat = variante.get("featured_image")
    if isinstance(feat, dict) and feat.get("src"):
        url = feat["src"]

    if not url:
        imagenes = producto.get("images") or []
        if imagenes and isinstance(imagenes[0], dict):
            url = imagenes[0].get("src", "")

    if not url:
        img_principal = producto.get("image")
        if isinstance(img_principal, dict):
            url = img_principal.get("src", "")

    url = str(url or "").strip()
    if url.startswith("//"):
        url = "https:" + url
    elif url.startswith("http://"):
        url = "https://" + url[7:]

    return url


def actualizar_base_datos():
    conexion = sqlite3.connect("cafes.db")
    cursor = conexion.cursor()

    cursor.execute("DROP TABLE IF EXISTS cafes")
    cursor.execute("""
        CREATE TABLE cafes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tienda TEXT,
            nombre TEXT,
            precio INTEGER,
            gramos INTEGER,
            disponible INTEGER,
            url TEXT,
            imagen TEXT,
            fecha TEXT
        )
    """)

    fecha_hoy = datetime.now().strftime("%Y-%m-%d %H:%M")
    total_guardados = 0
    vistos = set()

    for tienda in TIENDAS:
        nombre_tienda = tienda["nombre"]
        url_limpia = tienda["url"].rstrip("/")
        url_json = f"{url_limpia}/products.json?limit=250"

        parsed = urlparse(url_limpia)
        dominio = f"{parsed.scheme}://{parsed.netloc}"

        print(f"Buscando cafés en {nombre_tienda} ({url_limpia})...")
        try:
            respuesta = requests.get(
                url_json,
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=15,
            )
            respuesta.raise_for_status()
            productos = respuesta.json().get("products", [])
        except Exception as error:
            print(f"  No se pudo leer {nombre_tienda}: {error}")
            continue

        for producto in productos:
            url_producto = f"{dominio}/products/{producto['handle']}"

            for variante in producto.get("variants", []):
                precio = int(float(variante["price"]))
                gramos = obtener_gramos(variante, producto["title"])
                disponible = 1 if variante.get("available") else 0
                imagen_url = obtener_imagen(producto, variante)

                # Evita repetir moliendas al mismo precio o cafés que estén en 2 categorías
                clave = (nombre_tienda, url_producto, precio, gramos, disponible)
                if clave in vistos:
                    continue
                vistos.add(clave)

                titulo_var = variante.get("title", "")
                if titulo_var and titulo_var != "Default Title" and len(producto["variants"]) > 1:
                    nombre_final = f"{producto['title']} ({titulo_var})"
                else:
                    nombre_final = producto["title"]

                cursor.execute("""
                    INSERT INTO cafes (tienda, nombre, precio, gramos, disponible, url, imagen, fecha)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (nombre_tienda, nombre_final, precio, gramos, disponible, url_producto, imagen_url, fecha_hoy))
                total_guardados += 1

    conexion.commit()
    conexion.close()
    print(f"¡Listo! Se guardaron {total_guardados} cafés en total.")
    return total_guardados


if __name__ == "__main__":
    actualizar_base_datos()