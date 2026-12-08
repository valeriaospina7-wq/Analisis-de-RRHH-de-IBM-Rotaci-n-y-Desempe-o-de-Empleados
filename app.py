import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Configuración de la página
st.set_page_config(
    page_title='Dashboard Ejecutivo de RRHH - IBM',
    page_icon='📊',
    layout='wide'
)

# Encabezado y narrativa orientada a audiencia no técnica
st.title('📊 Tablero Ejecutivo de Talento: Retención y Compensación')
st.markdown('''
Este panel está diseñado para **líderes y gerentes de Recursos Humanos**. Permite explorar de manera sencilla 
cómo el **departamento**, la **edad** y el **ingreso mensual** influyen en la decisión de los empleados de permanecer 
o salir de la organización.
''')
st.divider()

# Carga de datos con manejo de errores y pre-cálculo
@st.cache_data
def cargar_datos():
    ruta = r'C:\Users\DESKTOP\Desktop\ESPECIALIZACIÓN\PROGRAMACIÓN PARA EL ANÁLISIS DE DATOS\Tarea 3 - Componente práctico - Práctica simulada\WA_Fn-UseC_-HR-Employee-Attrition.csv'
    try:
        df = pd.read_csv(ruta)
        df['Rotacion_Num'] = (df['Attrition'] == 'Yes').astype(int)
        return df
    except FileNotFoundError:
        return None

df = cargar_datos()

if df is None:
    st.error('⚠️ No se encontró el archivo CSV en la ruta especificada. Verifica la ubicación del archivo.')
    st.stop()

# Sidebar - Filtros interactivos (Selectbox categórico + Sliders numéricos)
with st.sidebar:
    st.header('🔍 Filtros de Exploración')
    
    # Filtro categórico
    opciones_depto = ['Todos'] + list(df['Department'].unique())
    categoria = st.selectbox('Departamento:', opciones_depto)
    
    # Filtros numéricos (Sliders)
    edad_min, edad_max = int(df['Age'].min()), int(df['Age'].max())
    rango_edad = st.slider(
        'Rango de Edad (años):',
        min_value=edad_min,
        max_value=edad_max,
        value=(edad_min, edad_max)
    )
    
    ing_min, ing_max = int(df['MonthlyIncome'].min()), int(df['MonthlyIncome'].max())
    rango_ingreso = st.slider(
        'Rango de Ingreso Mensual ($ USD):',
        min_value=ing_min,
        max_value=ing_max,
        value=(ing_min, ing_max),
        step=500
    )

# Aplicar filtros
df_filtrado = df[
    (df['Age'].between(rango_edad[0], rango_edad[1])) &
    (df['MonthlyIncome'].between(rango_ingreso[0], rango_ingreso[1]))
]

if categoria != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Department'] == categoria]

# Validación de datos vacíos
if df_filtrado.empty:
    st.warning('⚠️ No hay empleados que coincidan con los filtros seleccionados. Amplía los rangos en el panel izquierdo.')
    st.stop()

# Organización en secciones mediante pestañas
tab1, tab2, tab3, tab4 = st.tabs([
    '📋 1. Exploración General',
    '📈 2. Visualizaciones',
    '🔬 3. Validación Estadística',
    '💡 4. Hallazgos y Recomendaciones'
])

# --- SECCIÓN 1: EXPLORACIÓN ---
with tab1:
    st.subheader(f'Indicadores Clave de Talento ({categoria})')
    col1, col2, col3, col4 = st.columns(4)
    
    col1.metric('Total de Empleados', f"{len(df_filtrado):,}")
    col2.metric('Ingreso Mensual Promedio', f"${df_filtrado['MonthlyIncome'].mean():,.0f}")
    col3.metric('Edad Promedio', f"{df_filtrado['Age'].mean():.1f} años")
    
    tasa_rotacion = df_filtrado['Rotacion_Num'].mean() * 100
    col4.metric('Tasa de Rotación', f"{tasa_rotacion:.1f}%")
    
    st.markdown('#### Vista previa de los colaboradores filtrados')
    columnas_mostrar = ['Department', 'JobRole', 'Age', 'MonthlyIncome', 'Attrition', 'PerformanceRating']
    st.dataframe(df_filtrado[columnas_mostrar].head(20), use_container_width=True)

# --- SECCIÓN 2: VISUALIZACIONES ---
with tab2:
    st.subheader(f'Comportamiento Salarial y Etario frente a la Rotación - {categoria}')
    
    col_g1, col_g2 = st.columns(2)
    
    with col_g1:
        st.markdown('**Distribución de Ingresos Mensuales por Estado**')
        fig1, ax1 = plt.subplots(figsize=(7, 4))
        sns.histplot(
            data=df_filtrado,
            x='MonthlyIncome',
            hue='Attrition',
            kde=True,
            palette={'Yes': '#E74C3C', 'No': '#2E86C1'},
            ax=ax1
        )
        ax1.set_xlabel('Ingreso Mensual ($ USD)')
        ax1.set_ylabel('Cantidad de Empleados')
        ax1.legend(title='¿Dejó la empresa?', labels=['Sí (Rotación)', 'No (Activo)'])
        st.pyplot(fig1)
        plt.close(fig1)
        
    with col_g2:
        st.markdown('**Distribución de Edad por Estado**')
        fig2, ax2 = plt.subplots(figsize=(7, 4))
        sns.boxplot(
            data=df_filtrado,
            x='Attrition',
            y='Age',
            palette={'Yes': '#E74C3C', 'No': '#2E86C1'},
            ax=ax2
        )
        ax2.set_xlabel('¿Dejó la empresa? (No = Activo | Yes = Rotación)')
        ax2.set_ylabel('Edad (años)')
        st.pyplot(fig2)
        plt.close(fig2)

# --- SECCIÓN 3: PRUEBA ESTADÍSTICA ---
with tab3:
    st.subheader('¿Influye realmente el salario en la salida de los empleados?')
    st.markdown('''
    Para evitar tomar decisiones basadas en simples coincidencias, aplicamos una prueba matemática 
    (**Prueba U de Mann-Whitney**) que compara los sueldos de quienes se van frente a quienes se quedan.
    ''')
    
    grupo_si = df_filtrado[df_filtrado['Attrition'] == 'Yes']['MonthlyIncome']
    grupo_no = df_filtrado[df_filtrado['Attrition'] == 'No']['MonthlyIncome']
    
    if len(grupo_si) > 1 and len(grupo_no) > 1:
        stat, p_valor = stats.mannwhitneyu(grupo_si, grupo_no)
        
        c1, c2 = st.columns(2)
        c1.metric('Salario Mediano (Quienes se van)', f"${grupo_si.median():,.0f}")
        c2.metric('Salario Mediano (Quienes se quedan)', f"${grupo_no.median():,.0f}")
        
        st.divider()
        if p_valor < 0.05:
            st.success(f'''
            ✅ **Conclusión de Negocio (Diferencia Confirmada):** 
            Existe una diferencia salarial real y significativa entre ambos grupos (valor p = {p_valor:.4f}). 
            El nivel de ingresos **sí es un factor determinante** en la rotación bajo los filtros actuales.
            ''')
        else:
            st.info(f'''
            ℹ️ **Conclusión de Negocio (Sin Diferencia Clara):** 
            La diferencia salarial observada entre ambos grupos podría deberse al azar (valor p = {p_valor:.4f}). 
            Bajo los filtros actuales, la rotación parece estar impulsada por otros factores distintos al sueldo base.
            ''')
    else:
        st.warning('⚠️ Se necesitan al menos 2 empleados en cada grupo (Activos y Rotación) para realizar la comparación estadística.')

# --- SECCIÓN 4: HALLAZGOS ---
with tab4:
    st.subheader('Resumen Ejecutivo y Acciones Recomendadas')
    
    prom_si = df_filtrado[df_filtrado['Attrition'] == 'Yes']['MonthlyIncome'].mean()
    prom_no = df_filtrado[df_filtrado['Attrition'] == 'No']['MonthlyIncome'].mean()
    edad_si = df_filtrado[df_filtrado['Attrition'] == 'Yes']['Age'].mean()
    
    st.markdown(f'''
    ### 📌 Principales Descubrimientos en {categoria}:
    * **Nivel de Rotación:** Actualmente la tasa de salida se ubica en **{tasa_rotacion:.1f}%** sobre un total de **{len(df_filtrado):,}** colaboradores analizados.
    * **Brecha de Compensación:** Los colaboradores que deciden abandonar la compañía perciben un ingreso promedio de **${prom_si:,.0f}**, mientras que quienes permanecen promedian **${prom_no:,.0f}**.
    * **Perfil Etario en Riesgo:** La edad promedio del personal que rota es de **{edad_si:.1f} años**, lo que permite focalizar estrategias de desarrollo de carrera en este segmento.
    
    ### 🎯 Recomendaciones para Recursos Humanos:
    1. **Revisión de Bandas Salariales:** Auditar los puestos con ingresos cercanos al promedio de salida para asegurar competitividad frente al mercado.
    2. **Planes de Retención Temprana:** Diseñar incentivos no monetarios y rutas de crecimiento claras para los perfiles más jóvenes dentro de **{categoria}**.
    3. **Monitoreo Continuo:** Utilizar los filtros laterales para identificar qué rangos salariales específicos concentran la mayor fuga de talento.
    ''')
