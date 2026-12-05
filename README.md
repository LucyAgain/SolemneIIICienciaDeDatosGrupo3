# Bank Marketing — Grupo 3

Proyecto de la Solemne 3 de Introducción a la Ciencia de Datos, desarrollado siguiendo CRISP-DM.

## Aplicación publicada

**[Abrir el dashboard en Streamlit](https://solemneiiicienciadedatosgrupo3.streamlit.app/)**

Publicación comunicada por el grupo el 5 de diciembre de 2026. La aplicación debe mantenerse accesible sin credenciales desde la entrega hasta la publicación de las notas.

## Integrantes

- Leandro Exequiel Apablaza Moraga
- Tomás Andrés Barría Melián
- Sebastián Marcelo Oyarzún Muñoz

## Objetivo y usuario

Identificar clientes que podrían suscribir un depósito a plazo usando información disponible antes de iniciar una campaña. El jefe de marketing podría utilizar los resultados para priorizar contactos y distribuir la capacidad de llamadas. Se propone un piloto antes de aplicar la priorización en una organización.

Criterio de éxito previo: recall de la clase positiva ≥0,70 en prueba. Precisión, F1 y average precision (AP) complementan la evaluación.

## Datos y metodología

Fuente: Moro, S., Rita, P., y Cortez, P. (2014). [Bank Marketing, UCI](https://doi.org/10.24432/C5K306), identificador 222, licencia CC BY 4.0. Versión de 45.211 registros, 16 predictores y objetivo `y` (suscribe: yes/no). UCI describe campañas de una institución bancaria portuguesa; la generación sintética no se informa explícitamente. Este proyecto no sintetiza observaciones.

- Muestra estratificada del 80% por `y`, semilla 3: 36.168 registros.
- Retiro de 1.447 filas con perfiles pre-campaña repetidos: quedan 34.721.
- División estratificada: 24.304 registros de entrenamiento y 10.417 de prueba.
- Exclusión de `duration`, `contact`, `day_of_week`, `month` y `campaign` por disponibilidad temporal.
- Desconocidos, imputación, codificación y escalado tratados en un Pipeline ajustado solo con entrenamiento.
- Tres atributos derivados con IA: contacto previo, saldo logarítmico y número de préstamos.
- PCA diagnóstico: 17 componentes explican 80,19% de varianza; no se utiliza en el clasificador final.
- Comparación de base mayoritaria y regresión logística ponderada, con cinco pliegues de validación.
- Modelo elegido: regresión logística, `class_weight="balanced"`, `C=10` y umbral aproximado 0,4443, seleccionado mediante predicciones fuera de pliegue del entrenamiento.
- La prueba no se usa para ajustar hiperparámetros ni umbral.

## Resultados en prueba reservada

| Métrica | Base mayoritaria | Regresión logística |
|---|---:|---:|
| Precisión positiva | 0,0000 | 0,1946 |
| Recall positivo | 0,0000 | 0,7066 |
| F1 positivo | 0,0000 | 0,3052 |
| Average precision | 0,1194 | 0,3516 |
| Exactitud | 0,8806 | 0,6158 |

| Clase real / Predicción | no | yes |
|---|---:|---:|
| no | 5.536 | 3.637 |
| yes | 365 | 879 |

Se cumple por poco el criterio de recall ≥0,70. Al priorizar el 43,4% de los registros se recupera el 70,7% de los suscriptores históricos. La precisión es 19,5%, aproximadamente 1,63 veces la prevalencia de prueba. No demuestra aumento causal de ventas ni rentabilidad.

## Funcionalidades

- Métricas oficiales de prueba y matriz de confusión interpretada.
- Filtro por ocupación y control de umbral exploratorio.
- Indicadores, matriz e histograma que se actualizan con los controles.
- Carga de nuevos registros CSV, predicción de clase y score, y descarga de resultados.
- Plantilla CSV descargable y mensajes claros ante datos inválidos o selección vacía.
- Fuente, contexto, hallazgo y limitaciones visibles.

Los escenarios exploratorios no alteran las métricas oficiales ni el umbral usado para predecir nuevos registros.

## Archivos necesarios

```text
app.py
modelo.py
requirements.txt
README.md
ejemplo_valido.csv
ejemplo_invalido.csv
resultados/
    modelo.joblib
    resumen.json
    prueba_dashboard.csv
```

`app.py` contiene la interfaz; `modelo.py`, transformaciones y validación; `modelo.joblib`, el Pipeline entrenado; `resumen.json`, configuración y métricas; `prueba_dashboard.csv`, la evidencia de prueba utilizada por el dashboard.

## Instalación y ejecución local — requisito 9.5

Descargar o clonar el repositorio. Abrir Anaconda Prompt en la carpeta que contiene `app.py` y ejecutar:

```bash
conda create -n taller-s17 python=3.14 -y
conda activate taller-s17
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abrir la dirección indicada por Streamlit, habitualmente http://localhost:8501. Detener con `Ctrl+C`.

Entorno de referencia: Python 3.14.6 y scikit-learn 1.9.0. Mantener las dependencias de `requirements.txt` para cargar el modelo. La aplicación utiliza artefactos locales: no necesita volver a entrenar ni descargar el dataset. Cargar únicamente el archivo `modelo.joblib` de este proyecto de confianza.

## Uso y formato de CSV

1. Revisar métricas oficiales y matriz.
2. Seleccionar ocupaciones y cambiar el umbral para explorar escenarios.
3. Descargar la plantilla o utilizar `ejemplo_valido.csv`.
4. Cargar el CSV, revisar clase/score y descargar predicciones.
5. Utilizar `ejemplo_invalido.csv` para comprobar el mensaje por columna faltante.

Columnas obligatorias:

```text
age,job,marital,education,default,balance,housing,loan,pdays,previous,poutcome
```

- `age`: entero de 18 a 100 años.
- `balance`: saldo medio anual en euros; puede ser negativo.
- `previous`: entero ≥0.
- `pdays`: entero ≥0, o -1 si no hubo contacto previo.
- Categorías: utilizar las opciones indicadas en la aplicación; `unknown` solo donde esté permitido.
- No admitir celdas vacías, valores numéricos no finitos ni categorías inválidas.
- Máximo 5.000 registros y 2 MB por archivo. No incluir nombres ni identificadores personales.

`yes` significa candidato a priorizar en el piloto; no garantiza contratación. El score no es una probabilidad calibrada.

## Validación y mantenimiento del despliegue

Se comprobó localmente la carga del dashboard, la reproducción de scores y matriz, los cambios de indicadores mediante controles, la selección vacía y su recuperación. La función compartida de validación rechazó siete tipos de entrada inválida. Estas pruebas no equivalen a una verificación continua del servicio público.

Después de cada actualización, abrir la URL en una ventana privada, comprobar que no solicite credenciales y probar filtros, umbral y CSV válido/inválido. Mantener la aplicación disponible hasta la publicación de notas.

El despliegue utiliza `app.py` como archivo principal y `requirements.txt` para las dependencias. Documentación: [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app).

## Limitaciones y propuesta de aplicación

Los datos son históricos, corresponden a un banco y contienen clientes previamente seleccionados para campañas. No hay ID personal para garantizar independencia ni validación temporal en este diseño. El retiro de perfiles repetidos modifica la población. Faltan costos y margen por depósito para estimar rentabilidad. Se deben examinar diferencias entre grupos y calibración antes de operar.

Se propone un piloto controlado frente al procedimiento habitual, con datos recientes, identificadores, fechas y costos. Medir conversión incremental, costo por suscripción y disparidades.

## Uso de IA y evidencia académica

Codex (OpenAI) apoyó programación, atributos, revisión crítica y borradores. Las consultas y decisiones se documentan en el informe y cuaderno entregados por el grupo; los integrantes deben declarar sus aportes reales.

Referencias a `Taller_S17_Grupo3.ipynb` (entregado junto con el informe; las posiciones incluyen celdas de texto):

| Evidencia | Celda |
|---|---:|
| Muestra y distribución | 4 |
| Calidad y partición | 6 |
| Exploración gráfica | 8 |
| Preparación y PCA | 10 |
| Validación y selección | 12 |
| Métricas y matriz | 14 |
| Interpretación y propuesta | 16 |
| Revisión crítica con IA | 19 |

