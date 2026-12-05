from pathlib import Path
import json
import joblib
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
from sklearn.metrics import confusion_matrix, precision_score, recall_score
from modelo import validar, BASE

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='Bank Marketing · Grupo 3',page_icon='📊',layout='wide')
@st.cache_resource
def cargar():
    return (json.loads((ROOT/'resultados/resumen.json').read_text(encoding='utf-8')),
            joblib.load(ROOT/'resultados/modelo.joblib'),pd.read_csv(ROOT/'resultados/prueba_dashboard.csv'))
s,model,data=cargar()
st.title('¿A quién priorizar antes de la campaña?')
st.write('Prototipo para el jefe de marketing: explorar una lista de clientes con mayor propensión histórica a suscribir un depósito. Una predicción no garantiza una venta ni mide el efecto de una llamada.')
st.caption('Grupo 3 · UCI Bank Marketing · versión de 45.211 registros · semilla 3')
st.subheader('Evaluación oficial · prueba reservada')
st.caption(f"Modelo y umbral congelados ({s['threshold']:.4f}); {s['test_n']:,} registros. Los controles inferiores no modifican estas métricas oficiales.")
cols=st.columns(4)
for col,key,label in zip(cols,['recall','precision','F1','AP'],['Recall yes','Precisión yes','F1 yes','Average precision']):
    col.metric(label,f"{s['metrics'][key]:.3f}")
st.write(f"Criterio recall ≥0,70: {'cumplido' if s['success'] else 'no cumplido'}. En prueba, priorizar {s['contact_rate']:.1%} de los registros recupera {s['metrics']['recall']:.1%} de los suscriptores; la precisión equivale a {s['lift']:.2f} veces la tasa base. Esto respalda probar una lista en un piloto, no afirmar rentabilidad.")
official=px.imshow(np.array(s['confusion']),x=['Predice no','Predice yes'],y=['Real no','Real yes'],text_auto=True,color_continuous_scale='Blues',labels={'color':'Registros'},title='Matriz de confusión oficial · número de registros')
st.plotly_chart(official,width='stretch')
st.caption('Falso positivo: se prioriza a quien no suscribió. Falso negativo: se omite a quien sí suscribió. Recall mide cobertura; precisión, aciertos entre priorizados.')
st.subheader('Explorar segmentos y escenarios')
st.info('Escenarios descriptivos sobre prueba: no elija un nuevo umbral definitivo con esta vista. Requeriría nueva validación independiente.')
c1,c2=st.columns(2)
jobs=c1.multiselect('Ocupaciones',sorted(data.job.unique()),default=sorted(data.job.unique()))
threshold=c2.slider('Umbral exploratorio del score',0.0,1.0,float(s['threshold']),.01)
seg=data[data.job.isin(jobs)].copy()
if seg.empty:
    st.warning('No hay registros para la selección. Seleccione al menos una ocupación.')
else:
    p=(seg.score>=threshold).astype(int)
    a,b,c,d=st.columns(4)
    a.metric('Registros del segmento',len(seg)); b.metric('Priorizados',int(p.sum()))
    c.metric('Recall del segmento',f'{recall_score(seg.real,p,zero_division=0):.3f}')
    d.metric('Precisión del segmento',f'{precision_score(seg.real,p,zero_division=0):.3f}')
    st.plotly_chart(px.imshow(confusion_matrix(seg.real,p,labels=[0,1]),x=['Predice no','Predice yes'],y=['Real no','Real yes'],text_auto=True,labels={'color':'Registros'},title='Matriz del segmento al umbral exploratorio'),width='stretch')
    graph=seg.assign(resultado=seg.real.map({0:'No suscribió',1:'Sí suscribió'}))
    fig=px.histogram(graph,x='score',color='resultado',nbins=30,barmode='overlay',labels={'score':'Score del modelo (0–1)','count':'Registros'},title='Distribución del score en el segmento')
    fig.add_vline(x=threshold,line_dash='dash'); fig.update_layout(yaxis_title='Registros'); st.plotly_chart(fig,width='stretch')
    if seg.real.nunique()<2: st.warning('El segmento contiene una sola clase: las métricas son limitadas; divisiones sin casos se muestran como 0.')
st.subheader('Predecir registros nuevos')
st.write('Cargue un CSV con el perfil disponible antes de la campaña. Se utiliza siempre el umbral oficial, independientemente del control exploratorio. No incluya nombres ni identificadores.')
st.download_button('Descargar plantilla CSV',(ROOT/'ejemplo_valido.csv').read_bytes(),'plantilla_bank.csv','text/csv')
with st.expander('Columnas, unidades y reglas'):
    st.write('Obligatorias: '+', '.join(BASE))
    st.write('age: 18–100 años; balance: saldo medio anual en euros (puede ser negativo); previous: contactos previos enteros ≥0; pdays: días enteros ≥0 o -1 si nunca fue contactado. No dejar celdas vacías.')
    st.json(s['categories'])
uploaded=st.file_uploader('Archivo CSV (máximo 5000 filas)',type=['csv'])
if uploaded is not None:
    try:
        if uploaded.size>2_000_000: raise ValueError('Archivo demasiado grande: límite 2 MB.')
        new=validar(pd.read_csv(uploaded,keep_default_na=False),s['categories'])
        scores=model.predict_proba(new)[:,1]
        result=new.assign(score=scores,clase_predicha=np.where(scores>=s['threshold'],'yes','no'))
        st.success(f'{len(result)} registros procesados. yes = priorizar en el piloto; no = menor prioridad, no certeza de rechazo.')
        st.dataframe(result,width='stretch')
        st.download_button('Descargar predicciones',result.to_csv(index=False).encode('utf-8'),'predicciones.csv','text/csv')
    except (ValueError,TypeError,UnicodeDecodeError,pd.errors.ParserError) as e:
        st.error('No se pudo procesar el CSV. '+str(e))
st.subheader('Alcance y siguiente paso')
st.write('Datos históricos de un banco portugués; no representan necesariamente clientes actuales. Sin ID no puede garantizarse independencia de personas. El score de una regresión ponderada no es una probabilidad calibrada. Edad y ocupación requieren revisar posibles disparidades. Antes de operar: validación temporal reciente, costos, consentimiento y piloto controlado con supervisión del jefe de marketing.')
st.markdown('Fuente: [UCI Bank Marketing · DOI 10.24432/C5K306](https://doi.org/10.24432/C5K306), Moro, Rita y Cortez; CC BY 4.0. Evidencia: Taller_S17_Grupo3.ipynb, celdas 14 y 16. Datos sintéticos: no informado explícitamente por UCI; el proyecto no genera observaciones sintéticas.')
