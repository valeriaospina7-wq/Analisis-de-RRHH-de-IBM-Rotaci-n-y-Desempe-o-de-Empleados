import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

# 1. Configuración inicial (siempre primero)
st.set_page_config(
    page_title="EDA Dashboard - RRHH", page_icon="📊", layout="wide"
)


# 2. Carga de datos con ruta relativa, pre-cálculos y manejo de errores
@st.cache_data
def cargar_datos():
    try:
        df = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")
        # Columnas numéricas auxiliares para cálculos rápidos
        df["Rotacion_Num"] = (df["Attrition"] == "Yes").astype(int)
        df["OverTime_Num"] = (df["OverTime"] == "Yes").astype(int)
        return df
    except FileNotFoundError:
        return None


df = cargar_datos()

if df is None:
    st.error(
        "❌ No se encontró el archivo CSV. Asegúrate de colocarlo en la misma carpeta que este script."
    )
    st.stop()

# 3. Encabezado narrativo para audiencia no técnica
st.title("📊 Análisis de RRHH: Rotación y Desempeño de Empleados")
st.markdown(
    "Dashboard interactivo para explorar los factores asociados a la rotación de personal y compensación
    cómo el **salario**, las **horas extra** y el **departamento** influyen en la retención de talento."
)
st.divider()

# 4. Sidebar con opción "Todos" para mejor UX
with st.sidebar:
    st.header("🔍 Filtros de Búsqueda")
    opciones_depto = ["Todos"] + list(df["Department"].unique())
    categoria = st.selectbox("Selecciona Departamento:", opciones_depto)

# Aplicar filtro
if categoria == "Todos":
    df_filtrado = df
else:
    df_filtrado = df[df["Department"] == categoria]

# Validación de datos vacíos
if df_filtrado.empty:
    st.warning("⚠️ No hay empleados que coincidan con los filtros seleccionados.")
    st.stop()

# 5. Métricas principales con lenguaje de negocio
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total de Empleados", f"{len(df_filtrado):,}")

col2.metric(
    "Ingreso Mensual Promedio", f"${df_filtrado['MonthlyIncome'].mean():,.0f}"
)

tasa_rotacion = df_filtrado["Rotacion_Num"].mean() * 100
tasa_global = df["Rotacion_Num"].mean() * 100
diferencia = tasa_rotacion - tasa_global

col3.metric(
    "Tasa de Rotación",
    f"{tasa_rotacion:.1f}%",
    delta=f"{diferencia:+.1f}% vs. empresa" if categoria != "Todos" else None,
    delta_color="inverse",
)

tasa_overtime = df_filtrado["OverTime_Num"].mean() * 100
col4.metric("Personal con Horas Extra", f"{tasa_overtime:.1f}%")

st.divider()

# 6. Visualizaciones con contexto (cruzando con Attrition) y cierre de figura
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    st.subheader(f"Ingresos Mensuales vs. Rotación ({categoria})")
    fig1, ax1 = plt.subplots(figsize=(7, 4))
    sns.histplot(
        data=df_filtrado,
        x="MonthlyIncome",
        hue="Attrition",
        kde=True,
        palette={"Yes": "#E74C3C", "No": "#2ECC71"},
        ax=ax1,
    )
    ax1.set_xlabel("Ingreso Mensual ($ USD)")
    ax1.set_ylabel("Cantidad de Empleados")
    ax1.legend(
        title="¿Dejó la empresa?", labels=["Sí (Rotación)", "No (Activo)"]
    )
    st.pyplot(fig1)
    plt.close(fig1)  # Liberar memoria

with col_graf2:
    st.subheader(f"Impacto de las Horas Extra en la Rotación ({categoria})")
    fig2, ax2 = plt.subplots(figsize=(7, 4))
    # Calcular tasa de rotación por grupo de horas extra
    resumen_ot = (
        df_filtrado.groupby("OverTime")["Rotacion_Num"].mean() * 100
    ).reset_index()
    sns.barplot(
        data=resumen_ot,
        x="OverTime",
        y="Rotacion_Num",
        hue="OverTime",
        palette={"Yes": "#E74C3C", "No": "#3498DB"},
        legend=False,
        ax=ax2,
    )
    ax2.set_xlabel("¿Realiza Horas Extra?")
    ax2.set_ylabel("Tasa de Rotación (%)")
    ax2.set_xticks([0, 1])
    ax2.set_xticklabels(["No hace horas extra", "Sí hace horas extra"])
    ax2.set_ylim(0, max(resumen_ot["Rotacion_Num"].max() * 1.25, 10))

    # Etiquetas de porcentaje encima de cada barra
    for p in ax2.patches:
        ax2.annotate(
            f"{p.get_height():.1f}%",
            (p.get_x() + p.get_width() / 2.0, p.get_height()),
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )
    st.pyplot(fig2)
    plt.close(fig2)  # Liberar memoria

st.divider()

# 7. Sección de Hallazgos Dinámicos para Gerencia
st.subheader(f"📋 Hallazgos Clave y Recomendaciones ({categoria})")

# Cálculos dinámicos según el filtro activo
corr_salario = df_filtrado["MonthlyIncome"].corr(df_filtrado["Rotacion_Num"])
corr_overtime = df_filtrado["OverTime_Num"].corr(df_filtrado["Rotacion_Num"])

ingreso_rotacion = df_filtrado[df_filtrado["Attrition"] == "Yes"][
    "MonthlyIncome"
].mean()
ingreso_activos = df_filtrado[df_filtrado["Attrition"] == "No"][
    "MonthlyIncome"
].mean()

rot_con_ot = (
    df_filtrado[df_filtrado["OverTime"] == "Yes"]["Rotacion_Num"].mean() * 100
)
rot_sin_ot = (
    df_filtrado[df_filtrado["OverTime"] == "No"]["Rotacion_Num"].mean() * 100
)

col_h1, col_h2 = st.columns(2)

with col_h1:
    if pd.notna(rot_con_ot) and pd.notna(rot_sin_ot):
        st.warning(
            f"**1. Impacto de las Horas Extra (`OverTime`)**\n\n"
            f"En **{categoria}**, existe una relación directa con la rotación (índice **{corr_overtime:+.2f}**). "
            f"La fuga de talento entre quienes hacen horas extra es del **{rot_con_ot:.1f}%**, "
            f"frente a solo un **{rot_sin_ot:.1f}%** en quienes tienen jornada regular. "
            f"La sobrecarga laboral es el principal detonante de renuncias."
        )
    else:
        st.warning(
            "**1. Impacto de las Horas Extra (`OverTime`)**\n\nNo hay suficientes datos en ambos grupos para comparar."
        )

with col_h2:
    if pd.notna(ingreso_rotacion) and pd.notna(ingreso_activos):
        st.info(
            f"**2. Impacto del Ingreso Mensual (`MonthlyIncome`)**\n\n"
            f"Se observa una relación inversa con la rotación (índice **{corr_salario:+.2f}**). "
            f"Los empleados que deciden irse ganan en promedio **${ingreso_rotacion:,.0f}**, "
            f"mientras que quienes permanecen ganan **${ingreso_activos:,.0f}**. "
            f"A menor salario aumenta el riesgo de salida, aunque no es el único factor."
        )
    else:
        st.info(
            "**2. Impacto del Ingreso Mensual (`MonthlyIncome`)**\n\nNo hay suficientes datos en ambos grupos para comparar salarios."
        )

if pd.notna(ingreso_activos):
    st.success(
        f"🎯 **Recomendación Ejecutiva para {categoria}:** "
        f"Priorizar planes de retención en el perfil de mayor riesgo: **empleados con salarios por debajo de ${ingreso_activos:,.0f} que realizan horas extra**. "
        f"Equilibrar las cargas de trabajo tendrá un impacto inmediato en la reducción de renuncias."
    )
