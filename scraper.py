import re
import sqlite3
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


def obtener_hora_chile():
    try:
        zona = ZoneInfo("America/Santiago")
    except Exception:
        zona = timezone(timedelta(hours=-3))
    return datetime.now(zona).strftime("%Y-%m-%d %H:%M")
from urllib.parse import urlparse
import requests

# ==========================================================
# TIENDAS BASE (se cargan siempre por defecto)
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

# Palabras que identifican accesorios o productos que NO son bolsas de café
PALABRAS_BLOQUEADAS = [
    "molino", "moledor", "cafetera", "prensa francesa", "chemex", "v60",
    "aeropress", "kalita", "moka", "italiana", "filtro", "filtros",
    "taza", "tazon", "tazón", "mug", "vaso", "termo", "botella",
    "gift card", "giftcard", "tarjeta de regalo", "suscripcion", "suscripción",
    "polera", "poleron", "polerón", "gorro", "jockey", "tote", "bolso",
    "taller", "curso", "cata", "libro", "revista", "balanza", "pesa",
    "hervidor", "kettle", "tamper", "jarra", "pitcher", "espumador",
    "cepillo", "limpiador", "descalcificador", "syrup", "jarabe",
    "matcha", "infusion", "infusión", "chai", "té ", "te verde", "te negro",
    "cacao", "galleta", "alfajor", "brownie", "dripper", "server", "portafiltro",
]


def crear_tabla_si_no_existe(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cafes (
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


def es_cafe_valido(producto, variante, gramos, precio):
    """Descarta accesorios, gift cards y pesos irreales para bolsas de café."""
    if precio <= 0 or gramos < 100 or gramos > 5000:
        return False

    texto_revisar = " ".join([
        str(producto.get("title", "")),
        str(producto.get("product_type", "")),
        str(variante.get("title", "")),
    ]).lower()

    for palabra in PALABRAS_BLOQUEADAS:
        if re.search(rf"\b{re.escape(palabra.strip())}\b", texto_revisar):
            return False

    return True


def obtener_gramos(variante, titulo_producto):
    """Busca el peso real en el texto (ej: 250 grs, 1 kg); si no sale, usa el peso de Shopify."""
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


def descargar_productos_shopify(url_tienda):
    """Intenta leer productos desde una URL de tienda o colección Shopify."""
    url_limpia = url_tienda.strip()
    if not url_limpia.startswith(("http://", "https://")):
        url_limpia = "https://" + url_limpia

    url_limpia = url_limpia.split("?")[0].rstrip("/")
    parsed = urlparse(url_limpia)
    if not parsed.netloc:
        return [], "", "El enlace ingresado no parece ser una dirección web válida."

    dominio = f"{parsed.scheme}://{parsed.netloc}"

    rutas_a_probar = []
    if parsed.path and parsed.path != "/":
        rutas_a_probar.append(f"{url_limpia}/products.json?limit=250")
    rutas_a_probar.append(f"{dominio}/products.json?limit=250")

    for url_json in rutas_a_probar:
        try:
            respuesta = requests.get(
                url_json,
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=12,
            )
            if respuesta.status_code == 200:
                datos = respuesta.json()
                productos = datos.get("products", [])
                if isinstance(productos, list) and len(productos) > 0:
                    return productos, dominio, ""
        except Exception:
            continue

    return [], dominio, "Esta tienda no usa Shopify o no tiene su catálogo público disponible."


def guardar_productos_tienda(cursor, nombre_tienda, productos, dominio, fecha_hoy, vistos):
    guardados = 0
    for producto in productos:
        url_producto = f"{dominio}/products/{producto['handle']}"

        for variante in producto.get("variants", []):
            try:
                precio = int(float(variante["price"]))
            except (TypeError, ValueError):
                continue

            gramos = obtener_gramos(variante, producto["title"])
            if not es_cafe_valido(producto, variante, gramos, precio):
                continue

            disponible = 1 if variante.get("available") else 0
            imagen_url = obtener_imagen(producto, variante)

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
            guardados += 1

    return guardados


def agregar_tienda(nombre_personalizado, url_tienda):
    """Valida una tienda nueva ingresada por el usuario y la guarda en la base de datos."""
    productos, dominio, error = descargar_productos_shopify(url_tienda)
    if error:
        return False, error, ""

    nombre_limpio = nombre_personalizado.strip()
    if not nombre_limpio:
        host = urlparse(dominio).netloc.replace("www.", "")
        nombre_limpio = host.split(".")[0].replace("-", " ").title()

    conexion = sqlite3.connect("cafes.db")
    cursor = conexion.cursor()
    crear_tabla_si_no_existe(cursor)

    cursor.execute("DELETE FROM cafes WHERE tienda = ?", (nombre_limpio,))

    fecha_hoy = obtener_hora_chile()
    vistos = set()
    guardar_productos_tienda(cursor, nombre_limpio, productos, dominio, fecha_hoy, vistos)

    cursor.execute(
        "SELECT COUNT(*) FROM cafes WHERE tienda = ? AND disponible = 1 AND gramos > 0",
        (nombre_limpio,),
    )
    validos = cursor.fetchone()[0]

    if validos == 0:
        cursor.execute("DELETE FROM cafes WHERE tienda = ?", (nombre_limpio,))
        conexion.commit()
        conexion.close()
        return False, f"Se leyó {nombre_limpio}, pero no se encontraron bolsas de café con stock y peso en gramos visible.", ""

    conexion.commit()
    conexion.close()
    return True, f"¡Listo! Se agregaron {validos} cafés de **{nombre_limpio}**.", nombre_limpio


def actualizar_base_datos(tiendas_extra=None):
    conexion = sqlite3.connect("cafes.db")
    cursor = conexion.cursor()

    cursor.execute("DROP TABLE IF EXISTS cafes")
    crear_tabla_si_no_existe(cursor)

    fecha_hoy = obtener_hora_chile()
    total_guardados = 0
    vistos = set()

    todas_las_tiendas = list(TIENDAS) + (tiendas_extra or [])

    for tienda in todas_las_tiendas:
        nombre_tienda = tienda["nombre"]
        productos, dominio, error = descargar_productos_shopify(tienda["url"])
        if error:
            print(f"No se pudo leer {nombre_tienda}: {error}")
            continue

        total_guardados += guardar_productos_tienda(
            cursor, nombre_tienda, productos, dominio, fecha_hoy, vistos
        )

    conexion.commit()
    conexion.close()
    print(f"¡Listo! Se guardaron {total_guardados} cafés en total.")
    return total_guardados


if __name__ == "__main__":
    actualizar_base_datos()