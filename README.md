# Bank Marketing — Grupo 3

Proyecto de la Solemne 3 de Introducción a la Ciencia de Datos, desarrollado siguiendo la metodología CRISP-DM.

## Integrantes

- Leandro Exequiel Apablaza Moraga
- Tomás Andrés Barría Melián
- Sebastián Marcelo Oyarzún Muñoz

## Aplicación pública

**Dashboard:** PEGAR_URL_PUBLICA

La aplicación debe estar disponible sin credenciales desde la entrega hasta la publicación de las notas.

## Objetivo y usuario

El proyecto busca identificar clientes que podrían suscribir un depósito a plazo usando información disponible antes de iniciar una campaña.

El usuario de los resultados es el jefe de marketing, quien podría utilizarlos para priorizar contactos y distribuir la capacidad de llamadas. La propuesta requiere un piloto antes de su aplicación real.

El criterio de éxito definido antes del modelado es obtener un recall de la clase positiva igual o superior a 0,70 en el conjunto de prueba.

## Fuente de los datos

- **Conjunto:** Bank Marketing, UCI Machine Learning Repository.
- **Identificador:** 222.
- **Autores:** S. Moro, P. Rita y P. Cortez.
- **Referencia:** https://doi.org/10.24432/C5K306
- **Licencia:** Creative Commons Attribution 4.0.
- **Versión utilizada:** 45.211 registros, 16 predictores y la variable objetivo `y`.
- **Objetivo:** suscripción a un depósito, indicada mediante `yes` o `no`.

UCI describe campañas de una institución bancaria portuguesa. La presencia de registros sintéticos no se informa explícitamente; este proyecto no genera observaciones sintéticas.

## Metodología

1. Selección de una muestra estratificada del 80% por `y`, con semilla 3: 36.168 registros.
2. Retiro de 1.447 filas con perfiles pre-campaña repetidos, dejando 34.721 registros.
3. División estratificada en entrenamiento y prueba: 24.304 y 10.417 registros, respectivamente.
4. Exclusión de `duration`, `contact`, `day_of_week`, `month` y `campaign`, porque describen la campaña actual y no se consideran disponibles antes de iniciarla.
5. Tratamiento de categorías desconocidas, imputación, codificación y escalado dentro del Pipeline de entrenamiento.
6. Creación de tres atributos con ayuda de IA: contacto previo, saldo logarítmico y número de préstamos.
7. Análisis PCA: 17 componentes explican el 80,19% de la varianza. Se utiliza como diagnóstico, no en el clasificador final.
8. Comparación de una línea base mayoritaria con regresión logística ponderada mediante validación cruzada de cinco pliegues.
9. Selección de hiperparámetros y umbral usando exclusivamente entrenamiento.
10. Evaluación final sobre prueba reservada.

El modelo seleccionado utiliza regresión logística con `class_weight="balanced"`, `C=10` y umbral aproximado de 0,4443.

## Resultados en prueba

| Métrica | Línea base mayoritaria | Regresión logística |
|---|---:|---:|
| Precisión de la clase positiva | 0,0000 | 0,1946 |
| Recall de la clase positiva | 0,0000 | 0,7066 |
| F1 de la clase positiva | 0,0000 | 0,3052 |
| Average precision (AP) | 0,1194 | 0,3516 |
| Exactitud | 0,8806 | 0,6158 |

### Matriz de confusión

| Clase real / Predicción | no | yes |
|---|---:|---:|
| no | 5.536 | 3.637 |
| yes | 365 | 879 |

Se cumple el criterio de recall ≥0,70, aunque por un margen pequeño.

Al priorizar el 43,4% de los registros de prueba, se recupera el 70,7% de los suscriptores históricos. La precisión es del 19,5%, equivalente a aproximadamente 1,63 veces la prevalencia de prueba.

Estos resultados muestran capacidad de priorización histórica, pero no demuestran aumento de ventas ni rentabilidad.

## Funcionalidades del dashboard

- Métricas oficiales del modelo sobre prueba reservada.
- Matriz de confusión con etiquetas e interpretación.
- Filtro por ocupación.
- Control de umbral exploratorio.
- Actualización de indicadores, matriz e histograma según los controles.
- Carga de nuevos registros mediante CSV.
- Predicción de clase y score por registro.
- Descarga de plantilla y predicciones.
- Mensajes claros ante entradas inválidas o selecciones vacías.
- Contexto, fuente de datos, hallazgos y limitaciones.

Los controles exploratorios no modifican las métricas oficiales ni el umbral utilizado para predecir registros nuevos.

## Estructura del repositorio

```text
app.py
modelo.py
requirements.txt
ejemplo_valido.csv
ejemplo_invalido.csv
README.md
resultados/
    modelo.joblib
    resumen.json
    prueba_dashboard.csv
```

- `app.py`: interfaz Streamlit y gráficos Plotly.
- `modelo.py`: transformaciones compartidas y validación de entradas.
- `requirements.txt`: dependencias necesarias para ejecutar la aplicación.
- `modelo.joblib`: Pipeline entrenado.
- `resumen.json`: métricas, configuración y categorías válidas.
- `prueba_dashboard.csv`: registros de prueba con sus etiquetas y scores.
- `ejemplo_valido.csv`: archivo de ejemplo para realizar predicciones.
- `ejemplo_invalido.csv`: archivo de ejemplo para demostrar el manejo de errores.

## Instalación y ejecución local

### Requisitos

- Anaconda o Miniconda.
- Python 3.14 para reproducir el entorno utilizado.
- Los archivos y carpetas indicados en la estructura del repositorio.

### Instrucciones

Descargar o clonar el repositorio. Abrir Anaconda Prompt y situarse en la carpeta que contiene `app.py`.

Ejecutar:

```bash
conda create -n taller-s17 python=3.14 -y
conda activate taller-s17
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abrir la dirección que indique Streamlit, habitualmente:

```text
http://localhost:8501
```

Para detener la aplicación, presionar `Ctrl+C` en la terminal.

La aplicación carga un modelo previamente entrenado; no necesita ejecutar el cuaderno ni descargar nuevamente los datos.

Se debe conservar la versión de scikit-learn indicada en `requirements.txt` para cargar el modelo serializado.

## Cómo utilizar la aplicación

1. Revisar las métricas oficiales y la matriz de confusión.
2. Seleccionar una o varias ocupaciones para explorar segmentos.
3. Modificar el umbral exploratorio y observar cómo cambian los priorizados y los errores.
4. Descargar la plantilla CSV o utilizar `ejemplo_valido.csv`.
5. Cargar el archivo en la sección de predicción.
6. Revisar el score y la clase predicha.
7. Descargar las predicciones si se desea.

La clase `yes` indica un candidato a priorizar en un piloto; no garantiza que suscribirá un depósito.

## Formato de los registros nuevos

El CSV debe contener estas columnas:

```text
age,job,marital,education,default,balance,housing,loan,pdays,previous,poutcome
```

Reglas principales:

- `age`: número entero entre 18 y 100 años.
- `balance`: saldo medio anual en euros; puede ser negativo.
- `previous`: número entero de contactos previos, mayor o igual a cero.
- `pdays`: número entero mayor o igual a cero, o `-1` cuando no hubo contacto previo.
- Las variables categóricas deben utilizar las opciones indicadas en la aplicación.
- No se admiten celdas vacías.
- Se permite `unknown` únicamente en las variables que incluyen esa categoría.
- Máximo 5.000 registros por archivo y 2 MB.
- No incluir nombres ni identificadores personales.

## Manejo de errores y comprobaciones

Se comprobaron localmente:

- Carga del dashboard.
- Coincidencia entre las predicciones del modelo y los resultados exportados.
- Coincidencia de la matriz de confusión.
- Actualización de indicadores mediante el filtro de ocupación.
- Actualización de resultados al modificar el umbral.
- Aviso ante una selección vacía y recuperación posterior.
- Rechazo de columnas faltantes, valores vacíos, categorías inválidas y valores numéricos no permitidos.

La validación de los CSV se comprobó mediante la función compartida de validación. La disponibilidad pública debe verificarse después del despliegue.

## Publicación en Streamlit Community Cloud

1. Subir a GitHub los archivos conservando la estructura indicada.
2. Iniciar sesión en https://share.streamlit.io/
3. Crear una aplicación y seleccionar el repositorio.
4. Elegir la rama correspondiente y `app.py` como archivo principal.
5. Seleccionar Python 3.14 en las opciones avanzadas.
6. Desplegar la aplicación.
7. Configurar su acceso público.
8. Abrir la URL en una ventana privada para comprobar que no solicita credenciales.
9. Probar los controles y la carga de CSV.
10. Añadir la URL pública al inicio de este README y a la portada del informe.

Documentación oficial:
https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app

## Limitaciones

- Los registros son históricos y corresponden a una institución bancaria portuguesa.
- La población ya fue seleccionada para campañas, por lo que no representa necesariamente a todos los clientes potenciales.
- No existe un identificador que permita garantizar independencia entre personas.
- Retirar perfiles repetidos modifica la población evaluada.
- La partición aleatoria no sustituye una validación temporal.
- El score de la regresión ponderada no es una probabilidad calibrada.
- No se dispone de costos de llamada ni beneficios por depósito para estimar rentabilidad.
- Deben revisarse posibles diferencias de desempeño entre grupos de clientes.

Antes de aplicar la priorización, se propone validar con datos recientes y realizar un piloto controlado frente al procedimiento habitual.

## Uso de inteligencia artificial

Se utilizó Codex, de OpenAI, como apoyo para programación, ingeniería de características, revisión crítica y preparación de borradores.

Las consultas, respuestas y decisiones técnicas se documentan en el cuaderno y en el informe entregados por el grupo. Los integrantes deben verificar los resultados y declarar sus contribuciones reales.

## Evidencia académica

El análisis completo se encuentra en `Taller_S17_Grupo3.ipynb`, entregado junto con el informe:

- Celda 4: muestra y distribución del objetivo.
- Celda 6: calidad y partición.
- Celda 8: gráficos exploratorios.
- Celda 10: transformaciones y PCA.
- Celda 12: validación y selección.
- Celda 14: métricas y matriz de confusión.
- Celda 16: interpretación y propuesta.
- Celda 19: revisión crítica con IA.

Las referencias cuentan todas las celdas, incluidas las de texto.
