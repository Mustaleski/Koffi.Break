import os
import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from scraper import actualizar_base_datos, agregar_tienda

st.set_page_config(page_title="Koffi Break | Comparador de Café", page_icon="☕", layout="centered")

# --- ESTILOS VISUALES PERSONALIZADOS ---
st.markdown("""
<style>
    .hero-box {
        background: linear-gradient(135deg, rgba(217, 119, 66, 0.18), rgba(129, 178, 154, 0.12));
        border: 1px solid rgba(217, 119, 66, 0.35);
        border-radius: 16px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1.2rem;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-sub {
        opacity: 0.85;
        margin-top: 0.3rem;
        margin-bottom: 0;
        font-size: 1rem;
    }
    .kpi-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(217, 119, 66, 0.28);
        border-radius: 12px;
        padding: 0.9rem 1rem;
        text-align: center;
    }
    .kpi-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        opacity: 0.75;
        margin-bottom: 0.2rem;
    }
    .kpi-value {
        font-size: 1.45rem;
        font-weight: 800;
        color: #E07A5F;
        margin: 0;
    }
    .kpi-detail {
        font-size: 0.78rem;
        opacity: 0.8;
        margin-top: 0.2rem;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .badge-best {
        display: inline-block;
        background: rgba(129, 178, 154, 0.2);
        color: #81B29A;
        border: 1px solid rgba(129, 178, 154, 0.45);
        font-size: 0.74rem;
        font-weight: 700;
        padding: 2px 9px;
        border-radius: 999px;
        margin-bottom: 0.35rem;
    }
    .price-kilo {
        font-size: 1.25rem;
        font-weight: 800;
        color: #E07A5F;
        margin-bottom: 0.1rem;
    }
</style>
""", unsafe_allow_html=True)

# Memoria de sesión para recordar las tiendas que agregue el usuario
if "tiendas_extra" not in st.session_state:
    st.session_state["tiendas_extra"] = []

# Si todavía no existe cafes.db, lo crea solo
if not os.path.exists("cafes.db"):
    with st.spinner("Descargando cafés por primera vez..."):
        actualizar_base_datos(st.session_state["tiendas_extra"])

# --- ENCABEZADO PRINCIPAL ---
st.markdown("""
<div class="hero-box">
    <p class="hero-title">☕ Koffi Break</p>
    <p class="hero-sub">Compara el precio real por kilo entre tostadurías de especialidad y suma tus tiendas favoritas.</p>
</div>
""", unsafe_allow_html=True)

# 1. Leemos toda la tabla directo a un DataFrame de Pandas
conexion = sqlite3.connect("cafes.db")
df = pd.read_sql_query("SELECT * FROM cafes", conexion)
conexion.close()

ultima_fecha = df["fecha"].max() if not df.empty else None

# Filtramos disponibles con peso válido y calculamos el precio por kilo en Pandas
df = df[(df["disponible"] == 1) & (df["gramos"] > 0)].copy()
df["precio_kilo"] = (df["precio"] * 1000 / df["gramos"]).round().astype(int)

tiendas_disponibles = sorted(df["tienda"].unique().tolist())

max_real = int(df["precio_kilo"].max()) if not df.empty else 80000
techo_slider = max(80000, ((max_real // 10000) + 1) * 10000)

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("🎛️ Filtros")
    tiendas_elegidas = st.multiselect(
        "Tiendas a comparar:",
        options=tiendas_disponibles,
        default=tiendas_disponibles,
    )
    precio_max = st.slider(
        "Precio máximo por kilo ($ CLP):",
        min_value=15000,
        max_value=techo_slider,
        value=techo_slider,
        step=1000,
    )

    st.divider()
    st.subheader("➕ Agregar tostaduría")
    st.caption("Pega el link de cualquier tienda de café que use Shopify para compararla al tiro.")

    with st.form("form_agregar_tienda", clear_on_submit=True):
        url_nueva = st.text_input("Link de la tienda:", placeholder="https://tostaduria.cl")
        nombre_nuevo = st.text_input("Nombre (opcional):", placeholder="Ej: We Are Four")
        enviar = st.form_submit_button("Agregar al comparador")

        if enviar:
            if not url_nueva.strip():
                st.warning("Pega primero el enlace de la tienda.")
            else:
                with st.spinner("Revisando catálogo de la tienda..."):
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
        st.caption(f"🕒 Última actualización: {ultima_fecha}")
    if st.button("🔄 Actualizar precios ahora"):
        with st.spinner("Actualizando tiendas..."):
            actualizar_base_datos(st.session_state["tiendas_extra"])
        st.rerun()

# --- BUSCADOR PRINCIPAL ---
busqueda = st.text_input("🔍 Buscar café (ej: grano, molido, colombia, etiopía, decaf):", "")

if not tiendas_elegidas:
    st.info("Selecciona al menos una tienda en la barra lateral para ver cafés.")
    st.stop()

# Filtramos y ordenamos del más barato al más caro por kilo
df_filtrado = df[
    (df["tienda"].isin(tiendas_elegidas))
    & (df["precio_kilo"] <= precio_max)
    & (df["nombre"].str.contains(busqueda, case=False, na=False, regex=False))
].sort_values("precio_kilo", ascending=True)

# --- TARJETAS DE RESUMEN (KPIs) ---
if not df_filtrado.empty:
    mejor_fila = df_filtrado.iloc[0]
    mejor_kilo_fmt = f"${int(mejor_fila['precio_kilo']):,}".replace(",", ".")
    prom_kilo_fmt = f"${int(round(df_filtrado['precio_kilo'].mean())):,}".replace(",", ".")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">🏆 Más barato / kg</div>
            <div class="kpi-value">{mejor_kilo_fmt}</div>
            <div class="kpi-detail">{mejor_fila['tienda']}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">📊 Promedio / kg</div>
            <div class="kpi-value">{prom_kilo_fmt}</div>
            <div class="kpi-detail">En {len(tiendas_elegidas)} tienda(s)</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">☕ En stock</div>
            <div class="kpi-value">{len(df_filtrado)}</div>
            <div class="kpi-detail">Opciones filtradas</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

# --- DOS PESTAÑAS: CATÁLOGO Y COMPARACIÓN ---
tab_catalogo, tab_stats = st.tabs(["☕ Catálogo", "📊 Comparación entre tiendas"])

with tab_catalogo:
    if df_filtrado.empty:
        st.info("No se encontraron cafés con los filtros actuales.")
    else:
        precio_mas_bajo = df_filtrado["precio_kilo"].min()

        for _, fila in df_filtrado.iterrows():
            with st.container(border=True):
                col_img, col_info, col_precio = st.columns([1.2, 3, 1.6])

                with col_img:
                    img_url = str(fila["imagen"] or "").strip()
                    if img_url.startswith("//"):
                        img_url = "https:" + img_url

                    if img_url.startswith("http"):
                        st.image(img_url, width=110)
                    else:
                        st.markdown("## ☕")

                with col_info:
                    if fila["precio_kilo"] == precio_mas_bajo:
                        st.markdown('<span class="badge-best">🏆 Mejor precio por kilo</span>', unsafe_allow_html=True)
                    st.markdown(f"**{fila['nombre']}**")
                    st.caption(f"🏪 {fila['tienda']}  ·  ⚖️ {fila['gramos']} g")
                    st.link_button("Ver en tienda ↗", fila["url"])

                with col_precio:
                    kilo_fmt = f"${int(fila['precio_kilo']):,}".replace(",", ".")
                    precio_fmt = f"${int(fila['precio']):,}".replace(",", ".")
                    st.markdown(f'<div class="price-kilo">{kilo_fmt} / kg</div>', unsafe_allow_html=True)
                    st.caption(f"Bolsa: {precio_fmt}")

with tab_stats:
    if df_filtrado.empty:
        st.info("No hay cafés con los filtros actuales para comparar.")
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

        fig, ax = plt.subplots(figsize=(7, 3.8))
        fig.patch.set_alpha(0.0)
        ax.set_facecolor("none")

        colores = ["#E07A5F", "#81B29A", "#F2CC8F", "#6C91BF", "#B5838D", "#E5989B"]
        barras = ax.bar(
            resumen["tienda"],
            resumen["promedio"],
            color=colores[: len(resumen)],
            width=0.48,
        )

        ax.set_title("Precio promedio por kilo según tostaduría", color="white", pad=14, fontweight="bold")
        ax.set_ylabel("CLP / kg", color="white")
        ax.set_ylim(0, resumen["promedio"].max() * 1.2)
        ax.grid(axis="y", linestyle="--", alpha=0.2, color="white")
        ax.set_axisbelow(True)
        ax.tick_params(colors="white")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color("#666666")
        ax.spines["left"].set_color("#666666")

        for barra in barras:
            altura = barra.get_height()
            ax.text(
                barra.get_x() + barra.get_width() / 2,
                altura,
                f"${int(round(altura)):,}".replace(",", "."),
                ha="center",
                va="bottom",
                color="white",
                fontweight="bold",
            )

        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Resumen por tostaduría")
        tabla_mostrar = resumen.copy()
        for col in ["minimo", "promedio", "maximo"]:
            tabla_mostrar[col] = tabla_mostrar[col].map(
                lambda x: f"${int(round(x)):,}".replace(",", ".")
            )
        tabla_mostrar.columns = [
            "Tienda",
            "Cafés",
            "Más barato / kg",
            "Promedio / kg",
            "Más caro / kg",
        ]
        st.dataframe(tabla_mostrar, hide_index=True)