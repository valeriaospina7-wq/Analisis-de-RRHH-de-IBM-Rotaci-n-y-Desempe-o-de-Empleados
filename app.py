import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

# Configuración de la página
st.set_page_config(page_title='EDA Dashboard', layout='wide')
st.title('Análisis de RRHH de IBM: Rotación y Desempeño de Empleados')
st.markdown(
    'Explora cómo los ingresos mensuales y el departamento se relacionan con la rotación de personal.'
)
st.divider()


# Carga de datos con manejo de errores (Buenas prácticas)
@st.cache_data
def cargar_datos():
    ruta = r'C:\Users\DESKTOP\Desktop\ESPECIALIZACIÓN\PROGRAMACIÓN PARA EL ANÁLISIS DE DATOS\Tarea 3 - Componente práctico - Práctica simulada\WA_Fn-UseC_-HR-Employee-Attrition.csv'
    try:
        df = pd.read_csv(ruta)
        # Pre-cálculo para evitar operaciones repetidas
        df['Rotacion_Num'] = (df['Attrition'] == 'Yes').astype(int)
        return df
    except FileNotFoundError:
        return None


df = cargar_datos()

if df is None:
    st.error(
        '⚠️ No se encontró el archivo CSV en la ruta especificada. Verifica el nombre o ubicación del archivo.'
    )
    st.stop()

# Sidebar - Filtros con opción "Todos" (Mejora UX)
with st.sidebar:
    st.header('Filtros')
    opciones_depto = ['Todos'] + list(df['Department'].unique())
    categoria = st.selectbox('Selecciona Departamento:', opciones_depto)

# Filtrado de datos
if categoria == 'Todos':
    df_filtrado = df
else:
    df_filtrado = df[df['Department'] == categoria]

# Métricas (Se mantienen tus etiquetas originales)
col1, col2, col3 = st.columns(3)
col1.metric('Registros', len(df_filtrado))
col2.metric('Ingreso Promedio', f"${df_filtrado['MonthlyIncome'].mean():,.0f}")
tasa_rotacion = df_filtrado['Rotacion_Num'].mean() * 100
col3.metric('Tasa de Rotación', f'{tasa_rotacion:.1f}%')

st.divider()

# Visualización cruzando Ingresos Mensuales y Rotación (Mejora UX + Eficiencia de memoria)
st.subheader(
    f'Distribución de Ingresos Mensuales y Rotación - {categoria}'
)
fig, ax = plt.subplots(figsize=(8, 4))

sns.histplot(
    data=df_filtrado,
    x='MonthlyIncome',
    hue='Attrition',
    kde=True,
    palette={'Yes': '#E74C3C', 'No': '#3498DB'},
    ax=ax,
)

ax.set_xlabel('Ingreso Mensual ($)')
ax.set_ylabel('Frecuencia')
ax.legend(title='Rotación (Attrition)', labels=['Sí', 'No'])

st.pyplot(fig)
plt.close(fig)  # Cierre de figura para evitar fugas de memoria
