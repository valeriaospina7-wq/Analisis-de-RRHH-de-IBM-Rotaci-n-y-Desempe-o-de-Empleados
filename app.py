import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import streamlit as st

# 1. Configuración inicial (siempre primero)
st.set_page_config(
    page_title="EDA Dashboard - RRHH", page_icon="📊", layout="wide"
)


# 2. Carga de datos con ruta relativa y manejo de errores
@st.cache_data
def cargar_datos():
    try:
        df = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")
        df["Rotacion_Num"] = (df["Attrition"] == "Yes").astype(int)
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
    "Utiliza los filtros del panel izquierdo para explorar cómo el **salario** y el **departamento** influyen en la retención de talento."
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

# 5. Métricas con lenguaje de negocio
col1, col2, col3 = st.columns(3)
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
    delta=f"{diferencia:+.1f}% vs. promedio empresa"
    if categoria != "Todos"
    else None,
    delta_color="inverse",  # Rojo si sube la rotación, verde si baja
)

st.divider()

# 6. Visualización con contexto (cruzando con Attrition) y cierre de figura
st.subheader(f"Distribución de Ingresos por Estado de Rotación ({categoria})")
fig, ax = plt.subplots(figsize=(9, 4))
sns.histplot(
    data=df_filtrado,
    x="MonthlyIncome",
    hue="Attrition",
    kde=True,
    palette={"Yes": "#E74C3C", "No": "#2ECC71"},
    ax=ax,
)
ax.set_xlabel("Ingreso Mensual ($ USD)")
ax.set_ylabel("Cantidad de Empleados")
ax.legend(title="¿Dejó la empresa?", labels=["Sí (Rotación)", "No (Activo)"])

st.pyplot(fig)
plt.close(fig)  # Buena práctica para liberar memoria

# 7. Conclusión automática para directivos
ingreso_rotacion = df_filtrado[df_filtrado["Attrition"] == "Yes"][
    "MonthlyIncome"
].mean()
ingreso_activos = df_filtrado[df_filtrado["Attrition"] == "No"][
    "MonthlyIncome"
].mean()

st.info(
    f"💡 **Hallazgo clave:** En **{categoria}**, los empleados que deciden irse ganan en promedio **${ingreso_rotacion:,.0f}**, frente a **${ingreso_activos:,.0f}** de quienes permanecen."
)
 Hallazgo Clave: El salario influye, pero no es el único factor
• ¿Qué muestran los datos? Existe una relación inversa moderada-baja entre el Ingreso Mensual y la Rotación (-0.16). Esto indica que, aunque quienes ganan menos tienden a irse un poco más, el salario por sí solo no explica todas las renuncias.
• Acción recomendada: Revisar los sueldos de los cargos operativos más bajos, pero complementar esta medida con mejoras en clima laboral y carga de horas extra.
