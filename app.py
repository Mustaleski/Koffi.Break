import base64
import os
import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from scraper import actualizar_base_datos, agregar_tienda


def buscar_archivo_logo():
    for nombre in ["logo.png", "logo.jpg", "logo.jpeg"]:
        if os.path.exists(nombre):
            return nombre
    return None


def cargar_logo_data_uri(ruta):
    if not ruta:
        return ""
    ext = ruta.rsplit(".", 1)[-1].lower()
    mime = "image/png" if ext == "png" else "image/jpeg"
    with open(ruta, "rb") as f:
        codificado = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{codificado}"


RUTA_LOGO = buscar_archivo_logo()
LOGO_URI = cargar_logo_data_uri(RUTA_LOGO)

st.set_page_config(
    page_title="Koffi Break | Café de Especialidad",
    page_icon=RUTA_LOGO if RUTA_LOGO else "☕",
    layout="wide",
)

GRAMOS_POR_TAZA = 18

# --- PALETA ARTESANAL LUMINOSA: CREMA, TERRACOTA Y SALVIA ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    .stApp {
        background-color: #F7F3EB;
        color: #241E1A;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 1120px;
        padding-top: 2rem;
        padding-bottom: 2.5rem;
    }

    div[data-testid="stCaptionContainer"] p {
        color: #6B5E54 !important;
    }

    section[data-testid="stSidebar"] {
        background-color: #EFE9DD;
        border-right: 1px solid rgba(36, 30, 26, 0.1);
    }

    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        background-color: #FCF9F4 !important;
        border: 1px solid rgba(36, 30, 26, 0.18) !important;
        border-radius: 10px !important;
    }

    span[data-baseweb="tag"] {
        background-color: #4F6F52 !important;
        color: #FCF9F4 !important;
        border-radius: 6px !important;
    }
    span[data-baseweb="tag"] span {
        color: #FCF9F4 !important;
    }

    /* Cabecera orgánica con logo integrado */
    .editorial-header {
        background: linear-gradient(135deg, #FCF9F4 0%, #F1E9DC 100%);
        border: 1px solid rgba(36, 30, 26, 0.1);
        border-radius: 18px;
        padding: 1.6rem 2rem;
        margin-bottom: 1.2rem;
        display: flex;
        align-items: center;
        gap: 1.5rem;
        flex-wrap: wrap;
    }
    .brand-logo {
        width: 96px;
        height: 96px;
        object-fit: contain;
        mix-blend-mode: multiply;
        flex-shrink: 0;
    }
    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 0.7rem;
        margin-bottom: 0.8rem;
        padding-bottom: 0.8rem;
        border-bottom: 1px solid rgba(36, 30, 26, 0.1);
    }
    .sidebar-logo {
        width: 44px;
        height: 44px;
        object-fit: contain;
        mix-blend-mode: multiply;
    }
    .sidebar-brand-name {
        font-family: 'Fraunces', serif;
        font-size: 1.25rem;
        font-weight: 700;
        color: #241E1A;
        line-height: 1.1;
    }
    .editorial-kicker {
        display: inline-block;
        font-size: 0.72rem;
        letter-spacing: 2px;
        text-transform: uppercase;
        color: #4F6F52;
        background-color: rgba(79, 111, 82, 0.12);
        padding: 4px 10px;
        border-radius: 999px;
        font-weight: 700;
        margin-bottom: 0.55rem;
    }
    .editorial-title {
        font-family: 'Fraunces', serif;
        font-size: 2.7rem;
        font-weight: 700;
        color: #241E1A !important;
        line-height: 1.08;
        margin: 0;
    }
    .editorial-sub {
        color: #5C5047 !important;
        font-size: 0.98rem;
        margin-top: 0.45rem;
        margin-bottom: 0;
    }

    /* Acordeones (tutorial) */
    details[data-testid="stExpander"] {
        background-color: #FCF9F4 !important;
        border: 1px solid rgba(36, 30, 26, 0.12) !important;
        border-radius: 12px !important;
    }

    /* Tarjetas métricas (KPIs) */
    .kpi-card {
        background-color: #FCF9F4;
        border: 1px solid rgba(36, 30, 26, 0.1);
        border-radius: 14px;
        padding: 1.15rem 1.25rem;
        box-shadow: 0 2px 10px rgba(36, 30, 26, 0.03);
        transition: border-color 0.2s ease, transform 0.2s ease;
    }
    .kpi-card:hover {
        border-color: rgba(196, 91, 56, 0.45);
        transform: translateY(-2px);
    }
    .kpi-label {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 1.3px;
        color: #7A6C61;
        font-weight: 600;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-family: 'Fraunces', serif;
        font-size: 1.8rem;
        font-weight: 700;
        color: #C45B38;
        line-height: 1.15;
    }
    .kpi-detail {
        font-size: 0.82rem;
        color: #5C5047;
        margin-top: 0.3rem;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* Tarjetas de café */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FCF9F4;
        border: 1px solid rgba(36, 30, 26, 0.11) !important;
        border-radius: 16px !important;
        padding: 0.4rem;
        box-shadow: 0 3px 12px rgba(36, 30, 26, 0.04);
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: #C45B38 !important;
        box-shadow: 0 8px 20px rgba(196, 91, 56, 0.1);
        transform: translateY(-2px);
    }

    .roaster-tag {
        font-size: 0.72rem;
        letter-spacing: 1.4px;
        text-transform: uppercase;
        color: #4F6F52;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }
    .coffee-name {
        font-family: 'Fraunces', serif;
        font-size: 1.15rem;
        font-weight: 600;
        color: #241E1A;
        line-height: 1.3;
        margin-bottom: 0.45rem;
    }
    .badge-best {
        display: inline-block;
        background-color: rgba(79, 111, 82, 0.14);
        color: #38543B;
        border: 1px solid rgba(79, 111, 82, 0.35);
        font-size: 0.68rem;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        font-weight: 700;
        padding: 2px 9px;
        border-radius: 999px;
        margin-bottom: 0.45rem;
    }
    .price-kilo {
        font-size: 1.28rem;
        font-weight: 700;
        color: #C45B38;
        margin-top: 0.2rem;
    }
    .price-cup {
        display: inline-block;
        background-color: rgba(196, 91, 56, 0.1);
        color: #8F3E22;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: 8px;
        margin: 0.3rem 0 0.35rem 0;
    }
    .price-bag {
        font-size: 0.8rem;
        color: #6B5E54;
        margin-bottom: 0.65rem;
    }

    /* Botones */
    div[data-testid="stLinkButton"] a,
    .stButton > button,
    div[data-testid="stFormSubmitButton"] > button {
        background-color: #FCF9F4 !important;
        color: #241E1A !important;
        border: 1.5px solid #C45B38 !important;
        border-radius: 10px !important;
        font-size: 0.83rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.3px;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stLinkButton"] a:hover,
    .stButton > button:hover,
    div[data-testid="stFormSubmitButton"] > button:hover {
        background-color: #C45B38 !important;
        color: #FCF9F4 !important;
        border-color: #C45B38 !important;
    }
    div[data-testid="stLinkButton"] a:hover p,
    .stButton > button:hover p,
    div[data-testid="stFormSubmitButton"] > button:hover p {
        color: #FCF9F4 !important;
    }

    /* Pie de página */
    .footer-box {
        margin-top: 3rem;
        padding-top: 1.4rem;
        border-top: 1px solid rgba(36, 30, 26, 0.12);
        text-align: center;
        color: #7A6C61;
        font-size: 0.82rem;
    }
</style>
""", unsafe_allow_html=True)

if "tiendas_extra" not in st.session_state:
    st.session_state["tiendas_extra"] = []

if not os.path.exists("cafes.db"):
    with st.spinner("Cargando selección de cafés..."):
        actualizar_base_datos(st.session_state["tiendas_extra"])

# --- ENCABEZADO ARTESANAL CON LOGO ---
img_header_html = f'<img src="{LOGO_URI}" class="brand-logo" alt="Koffi Break logo" />' if LOGO_URI else ""
st.markdown(f"""
<div class="editorial-header">
    {img_header_html}
    <div style="flex: 1; min-width: 240px;">
        <div class="editorial-kicker">☕ Café de Especialidad · Chile</div>
        <h1 class="editorial-title">Koffi Break</h1>
        <p class="editorial-sub">Compara el valor real por kilogramo y por taza entre tostadurías independientes, y suma tus tiendas favoritas al instante.</p>
    </div>
</div>
""", unsafe_allow_html=True)

# --- MINI TUTORIAL EN PANTALLA PRINCIPAL ---
with st.expander("📖 ¿Cómo sumar tu tostaduría favorita para compararla?"):
    col_t1, col_t2, col_t3 = st.columns(3, gap="medium")
    with col_t1:
        st.markdown("**1. Abre la tienda**")
        st.caption("Entra en tu navegador a la tostaduría que quieras comparar y navega hasta su sección de **cafés en grano o molidos**.")
    with col_t2:
        st.markdown("**2. Copia el enlace**")
        st.caption("Copia la dirección de arriba (ej: `https://blackdrop.cl/collections/cafe` o `https://outletdelcafe.cl`).")
    with col_t3:
        st.markdown("**3. Pégalo en el menú**")
        st.caption("Abre la barra lateral izquierda (flecha **`>`** si estás en celular), pega el link en **Sumar tostaduría** y presiona **Agregar**.")
    st.caption("ℹ️ Compatible con tiendas hechas en **Shopify** (la mayoría de las tostadurías de especialidad). Koffi Break filtra automáticamente cafeteras, filtros y tazas para dejar solo café.")

# Lectura desde SQLite con Pandas
conexion = sqlite3.connect("cafes.db")
df = pd.read_sql_query("SELECT * FROM cafes", conexion)
conexion.close()

ultima_fecha = df["fecha"].max() if not df.empty else None

df = df[(df["disponible"] == 1) & (df["gramos"] > 0)].copy()
df["precio_kilo"] = (df["precio"] * 1000 / df["gramos"]).round().astype(int)
df["precio_taza"] = (df["precio_kilo"] * GRAMOS_POR_TAZA / 1000).round().astype(int)
df["tazas_bolsa"] = (df["gramos"] // GRAMOS_POR_TAZA).astype(int)

tiendas_disponibles = sorted(df["tienda"].unique().tolist())

max_real = int(df["precio_kilo"].max()) if not df.empty else 80000
techo_slider = max(80000, ((max_real // 10000) + 1) * 10000)

# --- BARRA LATERAL ---
with st.sidebar:
    if LOGO_URI:
        st.markdown(f"""
        <div class="sidebar-brand">
            <img src="{LOGO_URI}" class="sidebar-logo" alt="Logo" />
            <div class="sidebar-brand-name">Koffi Break</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### 🌿 Filtros")
    tiendas_elegidas = st.multiselect(
        "Tostadurías:",
        options=tiendas_disponibles,
        default=tiendas_disponibles,
    )
    precio_max = st.slider(
        "Tope por kilogramo ($ CLP):",
        min_value=15000,
        max_value=techo_slider,
        value=techo_slider,
        step=1000,
    )

    st.divider()
    st.markdown("### ➕ Sumar tostaduría")
    st.caption("Pega el link de una tienda Shopify para integrarla al instante.")

    with st.expander("❓ Ver guía rápida"):
        st.markdown("""
        1. Abre la sección de **café** de la tostaduría.
        2. Copia la URL de arriba y pégala abajo.
        3. Presiona **Agregar al catálogo**.

        **Ejemplos válidos:**
        - `https://blackdrop.cl/collections/cafe`
        - `https://outletdelcafe.cl`
        """)

    with st.form("form_agregar_tienda", clear_on_submit=True):
        url_nueva = st.text_input("Enlace web:", placeholder="https://tostaduria.cl/collections/cafe")
        nombre_nuevo = st.text_input("Nombre (opcional):", placeholder="Ej: Black Drop")
        enviar = st.form_submit_button("Agregar al catálogo", use_container_width=True)

        if enviar:
            if not url_nueva.strip():
                st.warning("Pega primero el enlace de la tienda.")
            else:
                with st.spinner("Leyendo catálogo y filtrando accesorios..."):
                    ok, mensaje, nombre_guardado = agregar_tienda(nombre_nuevo, url_nueva)
                if ok:
                    st.session_state["tiendas_extra"].append(
                        {"nombre": nombre_guardado, "url": url_nueva.strip()}
                    )
                    st.success(mensaje)
                    st.rerun()
                else:
                    st.error(mensaje)

    st.divider()
    if ultima_fecha:
        st.caption(f"Actualizado: {ultima_fecha}")
    if st.button("🔄 Actualizar precios", use_container_width=True):
        with st.spinner("Sincronizando tiendas..."):
            actualizar_base_datos(st.session_state["tiendas_extra"])
        st.rerun()

# --- BUSCADOR ---
busqueda = st.text_input(
    "🔍 Buscar por origen, proceso o molienda:",
    placeholder="Ej: Colombia, Etiopía, Honey, Grano, Decaf...",
)

if not tiendas_elegidas:
    st.info("Selecciona al menos una tostaduría en el menú lateral.")
    st.stop()

df_filtrado = df[
    (df["tienda"].isin(tiendas_elegidas))
    & (df["precio_kilo"] <= precio_max)
    & (df["nombre"].str.contains(busqueda, case=False, na=False, regex=False))
].sort_values("precio_kilo", ascending=True)

# --- MÉTRICAS SUPERIORES ---
if not df_filtrado.empty:
    mejor_fila = df_filtrado.iloc[0]
    mejor_kilo_fmt = f"${int(mejor_fila['precio_kilo']):,}".replace(",", ".")
    mejor_taza_fmt = f"${int(mejor_fila['precio_taza']):,}".replace(",", ".")
    prom_kilo_fmt = f"${int(round(df_filtrado['precio_kilo'].mean())):,}".replace(",", ".")
    prom_taza_fmt = f"${int(round(df_filtrado['precio_taza'].mean())):,}".replace(",", ".")

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Mejor valor / kg</div>
            <div class="kpi-value">{mejor_kilo_fmt}</div>
            <div class="kpi-detail">☕ ~{mejor_taza_fmt}/taza · {mejor_fila['tienda']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Promedio mercado / kg</div>
            <div class="kpi-value">{prom_kilo_fmt}</div>
            <div class="kpi-detail">☕ ~{prom_taza_fmt}/taza en {len(tiendas_elegidas)} tienda(s)</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Granos en stock</div>
            <div class="kpi-value">{len(df_filtrado)}</div>
            <div class="kpi-detail">Referencia: dosis estándar de {GRAMOS_POR_TAZA}g/taza</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

# --- PESTAÑAS ---
tab_catalogo, tab_stats = st.tabs(["☕ Catálogo de granos", "📊 Análisis por tostaduría"])

with tab_catalogo:
    if df_filtrado.empty:
        st.info("No hay cafés que coincidan con tu búsqueda actual.")
    else:
        precio_mas_bajo = df_filtrado["precio_kilo"].min()
        filas = list(df_filtrado.iterrows())

        for i in range(0, len(filas), 2):
            cols = st.columns(2, gap="medium")
            for j in range(2):
                if i + j < len(filas):
                    _, fila = filas[i + j]
                    with cols[j]:
                        with st.container(border=True):
                            c_img, c_txt = st.columns([1, 1.45], gap="medium")

                            with c_img:
                                img_url = str(fila["imagen"] or "").strip()
                                if img_url.startswith("//"):
                                    img_url = "https:" + img_url

                                if img_url.startswith("http"):
                                    st.image(img_url, use_container_width=True)
                                else:
                                    st.markdown("## ☕")

                            with c_txt:
                                if fila["precio_kilo"] == precio_mas_bajo:
                                    st.markdown(
                                        '<span class="badge-best">🌿 Mejor valor / kg</span>',
                                        unsafe_allow_html=True,
                                    )
                                st.markdown(
                                    f'<div class="roaster-tag">{fila["tienda"]} · {fila["gramos"]}G</div>',
                                    unsafe_allow_html=True,
                                )
                                st.markdown(
                                    f'<div class="coffee-name">{fila["nombre"]}</div>',
                                    unsafe_allow_html=True,
                                )

                                kilo_fmt = f"${int(fila['precio_kilo']):,}".replace(",", ".")
                                taza_fmt = f"${int(fila['precio_taza']):,}".replace(",", ".")
                                precio_fmt = f"${int(fila['precio']):,}".replace(",", ".")
                                tazas_txt = f"{int(fila['tazas_bolsa'])} tazas"

                                st.markdown(
                                    f'<div class="price-kilo">{kilo_fmt} <span style="font-size:0.8rem;font-weight:500;color:#6B5E54;">/ kg</span></div>',
                                    unsafe_allow_html=True,
                                )
                                st.markdown(
                                    f'<div class="price-cup">☕ ~{taza_fmt} / taza ({GRAMOS_POR_TAZA}g)</div>',
                                    unsafe_allow_html=True,
                                )
                                st.markdown(
                                    f'<div class="price-bag">Bolsa {fila["gramos"]}g: {precio_fmt} · rinde ~{tazas_txt}</div>',
                                    unsafe_allow_html=True,
                                )
                                st.link_button("Ver en tienda ↗", fila["url"], use_container_width=True)

with tab_stats:
    if df_filtrado.empty:
        st.info("No hay datos suficientes para comparar con los filtros actuales.")
    else:
        resumen = (
            df_filtrado.groupby("tienda", as_index=False)
            .agg(
                cafes=("nombre", "count"),
                minimo=("precio_kilo", "min"),
                promedio=("precio_kilo", "mean"),
                maximo=("precio_kilo", "max"),
                taza_prom=("precio_taza", "mean"),
            )
            .sort_values("promedio", ascending=True)
        )

        fig, ax = plt.subplots(figsize=(8, 3.8))
        fig.patch.set_alpha(0.0)
        ax.set_facecolor("none")

        paleta_artesanal = ["#C45B38", "#4F6F52", "#D49A42", "#8C5A3C", "#789461", "#A6634B"]
        barras = ax.bar(
            resumen["tienda"],
            resumen["promedio"],
            color=paleta_artesanal[: len(resumen)],
            width=0.42,
        )

        ax.set_title(
            "Precio promedio por kilogramo según tostaduría",
            color="#241E1A",
            pad=16,
            fontsize=12,
            fontweight="bold",
        )
        ax.set_ylabel("CLP / kg", color="#241E1A", fontsize=9.5)
        ax.set_ylim(0, resumen["promedio"].max() * 1.22)
        ax.grid(axis="y", linestyle="--", alpha=0.14, color="#241E1A")
        ax.set_axisbelow(True)
        ax.tick_params(colors="#241E1A", labelsize=9.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color("#B8ADA1")
        ax.spines["left"].set_color("#B8ADA1")

        for barra in barras:
            altura = barra.get_height()
            ax.text(
                barra.get_x() + barra.get_width() / 2,
                altura,
                f"${int(round(altura)):,}".replace(",", "."),
                ha="center",
                va="bottom",
                color="#241E1A",
                fontsize=9.5,
                fontweight="bold",
            )

        st.pyplot(fig)
        plt.close(fig)

        st.markdown("#### Resumen comparativo")
        tabla_mostrar = resumen.copy()
        for col in ["minimo", "promedio", "maximo", "taza_prom"]:
            tabla_mostrar[col] = tabla_mostrar[col].map(
                lambda x: f"${int(round(x)):,}".replace(",", ".")
            )
        tabla_mostrar.columns = [
            "Tostaduría",
            "Variedades",
            "Más barato / kg",
            "Promedio / kg",
            "Más caro / kg",
            f"Promedio / taza ({GRAMOS_POR_TAZA}g)",
        ]
        st.dataframe(tabla_mostrar, hide_index=True, use_container_width=True)

# --- PIE DE PÁGINA ---
fecha_pie = f" · Última sincronización: {ultima_fecha}" if ultima_fecha else ""
st.markdown(f"""
<div class="footer-box">
    <strong>Koffi Break</strong> · Comparador independiente de café de especialidad en Chile{fecha_pie}<br>
    Los precios son referenciales y se obtienen directamente desde los catálogos públicos de cada tostaduría. Cálculo por taza basado en una dosis estándar de {GRAMOS_POR_TAZA}g.
</div>
""", unsafe_allow_html=True)