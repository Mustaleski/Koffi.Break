import os
import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from scraper import actualizar_base_datos, agregar_tienda

st.set_page_config(
    page_title="Koffi Break | Café de Especialidad",
    page_icon="☕",
    layout="wide",
)

# --- PALETA ARTESANAL LUMINOSA: CREMA, TERRACOTA Y SALVIA ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    /* Fondo papel crema cálido y tinta espresso */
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
        padding-bottom: 3rem;
    }

    /* Forzar textos legibles sobre fondo claro (incluso con modo oscuro activo) */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp p, .stApp label, .stApp .stMarkdown {
        color: #241E1A;
    }

    div[data-testid="stCaptionContainer"] p {
        color: #6B5E54 !important;
    }

    /* Barra lateral color lino suave */
    section[data-testid="stSidebar"] {
        background-color: #EFE9DD;
        border-right: 1px solid rgba(36, 30, 26, 0.1);
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span {
        color: #241E1A;
    }

    /* Campos de texto y selectores cálidos */
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        background-color: #FCF9F4 !important;
        border: 1px solid rgba(36, 30, 26, 0.18) !important;
        border-radius: 10px !important;
        color: #241E1A !important;
    }
    div[data-baseweb="input"] input {
        color: #241E1A !important;
    }
    div[data-baseweb="input"] input::placeholder {
        color: #8C7E72 !important;
    }
    /* Etiquetas dentro del multiselect en verde salvia */
    span[data-baseweb="tag"] {
        background-color: #4F6F52 !important;
        color: #FCF9F4 !important;
        border-radius: 6px !important;
    }
    span[data-baseweb="tag"] span {
        color: #FCF9F4 !important;
    }

    /* Cabecera orgánica */
    .editorial-header {
        background: linear-gradient(135deg, #FCF9F4 0%, #F1E9DC 100%);
        border: 1px solid rgba(36, 30, 26, 0.1);
        border-radius: 18px;
        padding: 1.8rem 2rem;
        margin-bottom: 1.6rem;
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
        margin-bottom: 0.7rem;
    }
    .editorial-title {
        font-family: 'Fraunces', serif;
        font-size: 2.75rem;
        font-weight: 700;
        color: #241E1A !important;
        line-height: 1.08;
        margin: 0;
    }
    .editorial-sub {
        color: #5C5047 !important;
        font-size: 1rem;
        margin-top: 0.55rem;
        margin-bottom: 0;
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
    .price-bag {
        font-size: 0.82rem;
        color: #6B5E54;
        margin-bottom: 0.65rem;
    }

    /* Botones en terracota y espresso */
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

    /* Pestañas */
    button[data-baseweb="tab"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 600;
        color: #6B5E54 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #C45B38 !important;
    }
    div[data-baseweb="tab-highlight"] {
        background-color: #C45B38 !important;
    }

    /* Alertas suaves */
    div[data-testid="stAlert"] {
        background-color: #EFE9DD !important;
        color: #241E1A !important;
        border: 1px solid rgba(36, 30, 26, 0.12) !important;
        border-radius: 12px !important;
    }
</style>
""", unsafe_allow_html=True)

# Memoria de sesión para recordar las tiendas agregadas en vivo
if "tiendas_extra" not in st.session_state:
    st.session_state["tiendas_extra"] = []

if not os.path.exists("cafes.db"):
    with st.spinner("Cargando selección de cafés..."):
        actualizar_base_datos(st.session_state["tiendas_extra"])

# --- ENCABEZADO ARTESANAL ---
st.markdown("""
<div class="editorial-header">
    <div class="editorial-kicker">☕ Café de Especialidad · Chile</div>
    <h1 class="editorial-title">Koffi Break</h1>
    <p class="editorial-sub">Compara el valor real por kilogramo entre tostadurías independientes y suma tus favoritas al instante.</p>
</div>
""", unsafe_allow_html=True)

# Lectura desde SQLite con Pandas
conexion = sqlite3.connect("cafes.db")
df = pd.read_sql_query("SELECT * FROM cafes", conexion)
conexion.close()

ultima_fecha = df["fecha"].max() if not df.empty else None

df = df[(df["disponible"] == 1) & (df["gramos"] > 0)].copy()
df["precio_kilo"] = (df["precio"] * 1000 / df["gramos"]).round().astype(int)

tiendas_disponibles = sorted(df["tienda"].unique().tolist())

max_real = int(df["precio_kilo"].max()) if not df.empty else 80000
techo_slider = max(80000, ((max_real // 10000) + 1) * 10000)

# --- BARRA LATERAL ---
with st.sidebar:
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

    with st.form("form_agregar_tienda", clear_on_submit=True):
        url_nueva = st.text_input("Enlace web:", placeholder="https://tostaduria.cl")
        nombre_nuevo = st.text_input("Nombre (opcional):", placeholder="Ej: Black Drop")
        enviar = st.form_submit_button("Agregar al catálogo", use_container_width=True)

        if enviar:
            if not url_nueva.strip():
                st.warning("Pega primero el enlace de la tienda.")
            else:
                with st.spinner("Leyendo catálogo..."):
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
    prom_kilo_fmt = f"${int(round(df_filtrado['precio_kilo'].mean())):,}".replace(",", ".")

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Mejor valor / kg</div>
            <div class="kpi-value">{mejor_kilo_fmt}</div>
            <div class="kpi-detail">{mejor_fila['tienda']} · {mejor_fila['nombre']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Promedio mercado / kg</div>
            <div class="kpi-value">{prom_kilo_fmt}</div>
            <div class="kpi-detail">Entre {len(tiendas_elegidas)} tostaduría(s)</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Granos disponibles</div>
            <div class="kpi-value">{len(df_filtrado)}</div>
            <div class="kpi-detail">Ordenados de menor a mayor valor/kg</div>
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
                                precio_fmt = f"${int(fila['precio']):,}".replace(",", ".")
                                st.markdown(
                                    f'<div class="price-kilo">{kilo_fmt} <span style="font-size:0.8rem;font-weight:500;color:#6B5E54;">/ kg</span></div>',
                                    unsafe_allow_html=True,
                                )
                                st.markdown(
                                    f'<div class="price-bag">Bolsa {fila["gramos"]}g: {precio_fmt}</div>',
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
        for col in ["minimo", "promedio", "maximo"]:
            tabla_mostrar[col] = tabla_mostrar[col].map(
                lambda x: f"${int(round(x)):,}".replace(",", ".")
            )
        tabla_mostrar.columns = [
            "Tostaduría",
            "Variedades",
            "Más barato / kg",
            "Promedio / kg",
            "Más caro / kg",
        ]
        st.dataframe(tabla_mostrar, hide_index=True, use_container_width=True)