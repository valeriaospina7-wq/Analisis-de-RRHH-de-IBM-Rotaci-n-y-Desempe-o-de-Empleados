import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configuración de la página
st.set_page_config(page_title='EDA Dashboard', layout='wide')
st.title('Análisis de RRHH de IBM: Rotación y Desempeño de Empleados')
# Carga de datos
@st.cache_data
def cargar_datos():
    ruta = r'C:\Users\DESKTOP\Desktop\ESPECIALIZACIÓN\PROGRAMACIÓN PARA EL ANÁLISIS DE DATOS\Tarea 3 - Componente práctico - Práctica simulada\WA_Fn-UseC_-HR-Employee-Attrition.csv'
    return pd.read_csv(ruta)

df = cargar_datos()


# Sidebar - Filtros (con la sangría correcta de 4 espacios)
with st.sidebar:
    st.header('Filtros')
    categoria = st.selectbox(
        'Selecciona Departamento:', 
        df['Department'].unique())

# Filtrado de datos
df_filtrado = df[df['Department'] == categoria]

# Métricas
col1, col2, col3 = st.columns(3)
col1.metric('Registros', len(df_filtrado))
col2.metric('Ingreso Promedio', f"${df_filtrado['MonthlyIncome'].mean():,.0f}")
tasa_rotacion = (df_filtrado['Attrition'] == 'Yes').mean() * 100
col3.metric('Tasa de Rotación', f"{tasa_rotacion:.1f}%")

# Visualización
st.subheader(f'Distribución de Ingresos Mensuales - {categoria}')
fig, ax = plt.subplots(figsize=(8, 4))
sns.histplot(df_filtrado['MonthlyIncome'], kde=True, ax=ax)
ax.set_xlabel('Ingreso Mensual ($)')
ax.set_ylabel('Frecuencia')
st.pyplot(fig)
