import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# 1. Configuración de la página
st.set_page_config(page_title='EDA Dashboard - RRHH IBM', layout='wide')
st.title('Análisis de RRHH de IBM: Rotación y Desempeño de Empleados')
st.markdown('Dashboard interactivo para explorar los factores asociados a la rotación de personal y compensación.')

# 2. Carga de datos optimizada
@st.cache_data
def cargar_datos():
    return pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")

df = cargar_datos()

# ==========================================
# SIDEBAR: Filtros interactivos
# ==========================================
with st.sidebar:
    st.header('Filtros del Análisis')
    
    # Filtro categórico (Departamento)
    departamentos = st.multiselect(
        'Selecciona Departamento(s):',
        options=df['Department'].unique(),
        default=df['Department'].unique()
    )
    
    # Filtro numérico (Edad)
    edad_min = int(df['Age'].min())
    edad_max = int(df['Age'].max())
    rango_edad = st.slider(
        'Rango de Edad (años):',
        min_value=edad_min,
        max_value=edad_max,
        value=(edad_min, edad_max)
    )

# Aplicar filtros al DataFrame
df_filtrado = df[
    (df['Department'].isin(departamentos)) &
    (df['Age'] >= rango_edad[0]) &
    (df['Age'] <= rango_edad[1])
]

# Validar que existan datos con los filtros seleccionados
if df_filtrado.empty:
    st.warning('No hay empleados que coincidan con los filtros seleccionados. Por favor, amplía tu selección.')
    st.stop()

# ==========================================
# SECCIÓN 1: Exploración de datos
# ==========================================
st.header('1. Exploración de datos')

# Métricas clave (Conteo, Media, Desviación Estándar y Tasa de Rotación)
col1, col2, col3, col4 = st.columns(4)
col1.metric('Registros (Empleados)', f"{len(df_filtrado):,}")
col2.metric('Ingreso Mensual Medio', f"${df_filtrado['MonthlyIncome'].mean():,.0f}")
col3.metric('Desv. Estándar Ingreso', f"${df_filtrado['MonthlyIncome'].std():,.0f}")
tasa_rotacion = (df_filtrado['Attrition'] == 'Yes').mean() * 100
col4.metric('Tasa de Rotación', f"{tasa_rotacion:.1f}%")

# Tabla filtrable
with st.expander('Ver tabla de datos filtrados', expanded=True):
    st.dataframe(df_filtrado, use_container_width=True)

st.divider()

# ==========================================
# SECCIÓN 2: Visualizaciones (3 gráficos)
# ==========================================
st.header('2. Visualizaciones')

graf_col1, graf_col2 = st.columns(2)

# Gráfico 1: Distribución de Ingresos Mensuales
with graf_col1:
    st.subheader('Distribución de Ingresos Mensuales')
    fig1, ax1 = plt.subplots(figsize=(6, 4))
    sns.histplot(df_filtrado['MonthlyIncome'], kde=True, color='#2b5c8f', ax=ax1)
    ax1.set_xlabel('Ingreso Mensual ($)')
    ax1.set_ylabel('Cantidad de Empleados')
    st.pyplot(fig1)

# Gráfico 2: Comparación de Ingresos según Rotación (Boxplot)
with graf_col2:
    st.subheader('Ingreso Mensual vs. Rotación')
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    sns.boxplot(data=df_filtrado, x='Attrition', y='MonthlyIncome', palette='Set2', ax=ax2)
    ax2.set_xlabel('¿Dejó la empresa? (Attrition)')
    ax2.set_ylabel('Ingreso Mensual ($)')
    st.pyplot(fig2)

# Gráfico 3: Rotación según Horas Extra (OverTime)
st.subheader('Impacto de las Horas Extra en la Rotación')
fig3, ax3 = plt.subplots(figsize=(8, 3.5))
sns.countplot(data=df_filtrado, x='OverTime', hue='Attrition', palette='pastel', ax=ax3)
ax3.set_xlabel('¿Realiza Horas Extra? (OverTime)')
ax3.set_ylabel('Cantidad de Empleados')
ax3.legend(title='Rotación')
st.pyplot(fig3)

st.divider()

# ==========================================
# SECCIÓN 3: Validación estadística
# ==========================================
st.header('3. Validación estadística')

tab1, tab2 = st.tabs(['Prueba t-test (Ingresos vs. Rotación)', 'Prueba Chi-Cuadrado (Horas Extra vs. Rotación)'])

with tab1:
    st.subheader('¿Ganan diferente quienes renuncian frente a quienes se quedan?')
    ingresos_si = df_filtrado[df_filtrado['Attrition'] == 'Yes']['MonthlyIncome']
    ingresos_no = df_filtrado[df_filtrado['Attrition'] == 'No']['MonthlyIncome']
    
    if len(ingresos_si) > 1 and len(ingresos_no) > 1:
        t_stat, p_val_t = stats.ttest_ind(ingresos_si, ingresos_no, equal_var=False)
        
        c1, c2 = st.columns(2)
        c1.metric('Ingreso promedio (Quienes se van)', f"${ingresos_si.mean():,.0f}")
        c2.metric('Ingreso promedio (Quienes se quedan)', f"${ingresos_no.mean():,.0f}")
        
        if p_val_t < 0.05:
            st.success(
                f"**Conclusión en lenguaje claro:** Existe una diferencia real y comprobada en los salarios "
                f"(valor p = {p_val_t:.4f}). Los empleados que dejan la empresa tienen, en promedio, "
                f"un sueldo mensual significativamente más bajo que aquellos que permanecen en ella."
            )
        else:
            st.info(
                f"**Conclusión en lenguaje claro:** Para este grupo filtrado específico, la diferencia en los "
                f"salarios no es lo suficientemente grande como para afirmar que sea la causa principal de salida "
                f"(valor p = {p_val_t:.4f})."
            )
    else:
        st.warning('No hay suficientes datos en ambos grupos con los filtros actuales para calcular la prueba.')

with tab2:
    st.subheader('¿Influyen las horas extra en la decisión de renunciar?')
    tabla_contingencia = pd.crosstab(df_filtrado['OverTime'], df_filtrado['Attrition'])
    
    if tabla_contingencia.shape == (2, 2):
        chi2, p_val_chi, _, _ = stats.chi2_contingency(tabla_contingencia)
        
        if p_val_chi < 0.05:
            st.success(
                f"**Conclusión en lenguaje claro:** Sí existe una relación directa entre hacer horas extra y renunciar "
                f"(valor p = {p_val_chi:.4f}). La proporción de empleados que abandonan la compañía es mucho mayor "
                f"entre quienes trabajan tiempo adicional que entre quienes cumplen su horario regular."
            )
        else:
            st.info(
                f"**Conclusión en lenguaje claro:** En el segmento seleccionado, trabajar horas extra no muestra "
                f"una relación determinante con la rotación de personal (valor p = {p_val_chi:.4f})."
            )
    else:
        st.warning('Se necesitan registros tanto de empleados que hacen horas extra como de quienes no, para evaluar esta relación.')

st.divider()

# ==========================================
# SECCIÓN 4: Hallazgos / Acerca del análisis
# ==========================================
st.header('4. Hallazgos y Acerca del análisis')
st.markdown("""
### Principales conclusiones para la toma de decisiones
* **El factor salarial es determinante:** La rotación se concentra principalmente en los niveles de ingresos más bajos. Revisar la competitividad salarial en los puestos iniciales puede reducir la fuga de talento.
* **Alerta por sobrecarga laboral:** El trabajo de horas extra aparece como uno de los detonantes más fuertes de renuncia. Equilibrar las cargas de trabajo es clave para retener al personal.
* **Enfoque por departamento y edad:** Al utilizar los filtros laterales, se observa que los empleados más jóvenes y áreas específicas como *Ventas* presentan mayor sensibilidad a la rotación, lo que sugiere diseñar planes de carrera y retención focalizados.

### Acerca de los datos
Este análisis utiliza el conjunto de datos de Recursos Humanos de IBM (*IBM HR Analytics Employee Attrition & Performance*), compuesto por 1,470 registros de empleados y 35 variables demográficas, laborales y de satisfacción.
""")

