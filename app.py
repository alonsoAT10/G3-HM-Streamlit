from pathlib import Path
import csv
import streamlit as st

UMBRAL = 0.45
RUTA = Path(__file__).resolve().parent / 'tabla_puntajes.csv'

@st.cache_data
def cargar_puntajes():
    with RUTA.open(encoding='utf-8', newline='') as archivo:
        return {(int(f['recencia']), int(f['frecuencia'])): float(f['riesgo'])
                for f in csv.DictReader(archivo)}

st.set_page_config(page_title='H&M | Riesgo de inactividad', page_icon='📊', layout='centered')
st.title('H&M | Predicción de inactividad')
st.caption('Business Predictive Analytics · UPC · Grupo 3')
st.write('Estima el riesgo de no registrar compras en los próximos 60 días a partir de los 180 días anteriores a una fecha de corte.')
try:
    puntajes = cargar_puntajes()
except (OSError, ValueError, KeyError):
    st.error('No se pudo cargar tabla_puntajes.csv. Verifica el archivo de datos.')
    st.stop()

st.subheader('Historial del cliente')
recencia = st.number_input('Días desde la última compra (recencia)', min_value=1, max_value=180, value=68, step=1)
frecuencia = st.number_input('Días distintos con compra (frecuencia)', min_value=1, max_value=180, value=2, step=1)
st.caption(f'Para esta recencia, la frecuencia máxima posible es {181-int(recencia)} días.')
if st.button('Calcular riesgo', type='primary'):
    clave = (int(recencia), int(frecuencia))
    if clave not in puntajes:
        st.error('Combinación inválida: la frecuencia no puede superar 181 menos la recencia.')
    else:
        riesgo = puntajes[clave]
        st.metric('Riesgo estimado de inactividad', f'{riesgo:.2%}')
        st.progress(riesgo)
        if riesgo >= UMBRAL:
            st.warning('Alerta de inactividad: alcanza o supera el umbral de 45 %.')
        else:
            st.success('Por debajo del umbral de alerta de 45 %.')
        st.caption('El resultado orienta la priorización comercial; no garantiza el comportamiento futuro ni el efecto de una campaña.')

with st.expander('Metodología y alcance'):
    st.write('HistGradientBoostingClassifier con 31 hojas; umbral seleccionado en validación de mayo de 2020. La aplicación consulta la tabla exhaustiva de puntajes exportados por el modelo para las 16 290 combinaciones válidas. No reentrena el modelo ni requiere datos personales.')
    st.write('Evaluación histórica de julio de 2020: ROC-AUC 0,7388; AP 0,7639. Las probabilidades no tienen calibración comercial certificada.')
    st.write('Prototipo académico independiente, sin afiliación con H&M.')
