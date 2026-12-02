import os
import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from scraper import actualizar_base_datos

st.set_page_config(page_title="Comparador de Café", page_icon="☕", layout="centered")

# Si todavía no existe cafes.db (útil al subirlo a internet), lo crea solo
if not os.path.exists("cafes.db"):
    with st.spinner("Descargando cafés por primera vez..."):
        actualizar_base_datos()

st.title("☕ Comparador de Café")
st.write("Compara el precio real por kilo entre distintas tostadurías.")

# 1. Leemos toda la tabla directo a un DataFrame de Pandas
conexion = sqlite3.connect("cafes.db")
df = pd.read_sql_query("SELECT * FROM cafes", conexion)
conexion.close()

ultima_fecha = df["fecha"].max() if not df.empty else None

# Filtramos disponibles con peso válido y calculamos el precio por kilo en Pandas
df = df[(df["disponible"] == 1) & (df["gramos"] > 0)].copy()
df["precio_kilo"] = (df["precio"] * 1000 / df["gramos"]).round().astype(int)

tiendas_disponibles = sorted(df["tienda"].unique().tolist())

# Calculamos el techo del slider automáticamente (redondeado hacia arriba de 10 mil en 10 mil)
max_real = int(df["precio_kilo"].max()) if not df.empty else 80000
techo_slider = max(80000, ((max_real // 10000) + 1) * 10000)

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("Filtros")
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
    if ultima_fecha:
        st.caption(f"Última actualización: {ultima_fecha}")
    if st.button("🔄 Actualizar precios ahora"):
        with st.spinner("Actualizando tiendas..."):
            actualizar_base_datos()
        st.rerun()

# --- BUSCADOR PRINCIPAL ---
busqueda = st.text_input("Buscar café (ej: grano, molido, colombia, decaf):", "")

if not tiendas_elegidas:
    st.info("Selecciona al menos una tienda en la barra lateral para ver cafés.")
    st.stop()

# Filtramos el DataFrame de Pandas según tus controles y ordenamos de más barato a más caro
df_filtrado = df[
    (df["tienda"].isin(tiendas_elegidas))
    & (df["precio_kilo"] <= precio_max)
    & (df["nombre"].str.contains(busqueda, case=False, na=False, regex=False))
].sort_values("precio_kilo", ascending=True)

# --- DOS PESTAÑAS: CATÁLOGO Y COMPARACIÓN ---
tab_catalogo, tab_stats = st.tabs(["☕ Catálogo", "📊 Comparación entre tiendas"])

with tab_catalogo:
    if df_filtrado.empty:
        st.info("No se encontraron cafés con los filtros actuales.")
    else:
        st.caption(f"Mostrando {len(df_filtrado)} cafés ordenados del más barato al más caro por kilo")

        for _, fila in df_filtrado.iterrows():
            with st.container(border=True):
                col_img, col_info, col_precio = st.columns([1.2, 3, 1.5])

                with col_img:
                    img_url = str(fila["imagen"] or "").strip()
                    if img_url.startswith("//"):
                        img_url = "https:" + img_url

                    if img_url.startswith("http"):
                        st.image(img_url, width=110)
                    else:
                        st.markdown("## ☕")

                with col_info:
                    st.markdown(f"**{fila['nombre']}**")
                    st.caption(f"🏪 {fila['tienda']} · ⚖️ {fila['gramos']} g")
                    st.link_button("Ver en tienda", fila["url"])

                with col_precio:
                    kilo_fmt = f"${int(fila['precio_kilo']):,}".replace(",", ".")
                    precio_fmt = f"${int(fila['precio']):,}".replace(",", ".")
                    st.markdown(f"**{kilo_fmt} / kg**")
                    st.caption(f"Bolsa: {precio_fmt}")

with tab_stats:
    if df_filtrado.empty:
        st.info("No hay cafés con los filtros actuales para comparar.")
    else:
        # Resumen estadístico automático con Pandas (groupby)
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

        # Gráfico de barras con Matplotlib adaptado a modo oscuro
        fig, ax = plt.subplots(figsize=(7, 3.8))
        fig.patch.set_alpha(0.0)
        ax.set_facecolor("none")

        colores = ["#E07A5F", "#81B29A", "#F2CC8F", "#6C91BF", "#B5838D"]
        barras = ax.bar(
            resumen["tienda"],
            resumen["promedio"],
            color=colores[: len(resumen)],
            width=0.5,
        )

        ax.set_title("Precio promedio por kilo según tostaduría", color="white", pad=14)
        ax.set_ylabel("CLP / kg", color="white")
        ax.set_ylim(0, resumen["promedio"].max() * 1.18)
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

        # Tabla resumen formateada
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
        st.dataframe(tabla_mostrar, hide_index=True, use_container_width=True)