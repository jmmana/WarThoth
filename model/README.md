# Familia de modelos WarThoth

[English overview](../README.en.md#model-family) · [Versiones](../docs/VERSIONS.md) · [Entrenamiento](../docs/ML-TRAINING.md) · [Épica #4](https://github.com/jmmana/WarThoth/issues/4) · [Resultados](../research/RESULTS.md) · [Hugging Face y descarga sin conexión](../docs/HUGGING-FACE.md)

**Estado.** De **WarThoth 0.9B** hay dos versiones medidas, v0.1 y v0.2, y la v0.3 está en entrenamiento. Son ajustes finos de GLM-OCR. [Qué tiene cada versión y qué es un peso](../docs/VERSIONS.md). Nano, 2B y 4B siguen en planificación y no tienen base elegida. Todavía no hay pesos publicados.

## Cuándo tendría sentido cada variante

| Variante | Caso de uso | Qué comprobar |
| --- | --- | --- |
| **WarThoth Nano** | Una oficina procesa recibos en un equipo sin GPU dedicada. | ¿Reduce el consumo máximo de RAM y el tiempo por documento en CPU frente a 0.9B sin superar el riesgo permitido ni perder la cobertura mínima? |
| **WarThoth 0.9B** | Un equipo local procesa facturas de proveedores nuevos. | ¿Cuántas facturas acepta correctamente sin revisión dentro del presupuesto de memoria, latencia y riesgo? Comparar con la base sin ajustar y con los docentes. |
| **WarThoth 2B** | Una tabla continúa en la página siguiente con encabezados repetidos. | ¿Recupera más filas completas que 0.9B, con cantidades, precios e impuestos bien asociados, sin duplicar productos? |
| **WarThoth 4B** | Una factura combina tarifas, descuentos y retenciones. | ¿Disminuyen los errores críticos a igual cobertura frente a la mejor variante menor evaluada? Medir también el coste de memoria y tiempo. |

**Cómo interpretar los nombres.** La B expresa miles de millones de parámetros. Los objetivos de 0.9B, 2B y 4B equivalen aproximadamente a 900 millones, 2.000 millones y 4.000 millones. Nano describe el objetivo de uso en CPU y su tamaño queda abierto. Confirmaremos el nombre de cada variante al contar los parámetros. La versión, la cuantización, el peso en disco y la memoria durante la ejecución se registran por separado.

## Un contrato para las cuatro variantes

El cliente seleccionaría una sola variante. Los [modelos docentes](../research/MODELS.md) ayudarían a preparar ejemplos revisados durante el entrenamiento. La prueba de cada variante se ejecutará sin llamadas a los docentes. Si requiere un adaptador, su ficha identificará la base exacta que debe acompañarlo.

El [Engine](../engine/README.md) conservará los mismos [perfiles JSON](../docs/DOCUMENT-PROFILES.md) para carpeta, CLI, API y App. Validará la evidencia y los importes, separará los impuestos de cabecera y de línea y enviará los casos dudosos a revisión. Cada variante declarará los documentos, idiomas y países en los que se haya probado.

## Cómo decidir si ampliar la familia

1. **Establecer la referencia.** Evaluar la clase 0.9B en facturas en español con emisores y plantillas reservados. Medir por separado fotos, escaneos y PDF. Mantener pruebas propias para órdenes de compra, recibos y otras familias.
2. **Identificar el problema.** Si el límite es la memoria en CPU, estudiar Nano. Si fallan filas complejas, estudiar 2B. Si persisten errores críticos en los impuestos, evaluar 4B. Registrar la decisión de continuar o descartar cada propuesta.
3. **Comprobar la mejora.** Aplicar el [benchmark por variante](../docs/BENCHMARK.md#comparación-de-variantes) y conservar una [ficha por intento](../docs/BENCHMARK-RUN.md), incluidos fallos y regresiones. Usar una prueba independiente si el análisis de resultados anteriores influyó en el diseño.
4. **Preparar la distribución.** Completar una [ficha de modelo](../docs/MODEL-CARD.md) por versión, con sus requisitos, licencia y resultados reproducibles. Verificar los permisos de cada base, adaptador y conjunto de datos. Mantener los pesos de origen restringido separados de los experimentos abiertos según la [política de datos](../docs/DATASET-GOVERNANCE.md).

## Seguir un entrenamiento

Este comando lee en vivo el registro de un cuaderno de Kaggle y mantiene al día una página local con la etapa, el paso, el tiempo restante y las curvas. Necesita la CLI de Kaggle con la sesión iniciada.

```bash
python -m warthoth_lab.progress USUARIO/CUADERNO avance.html --title "WarThoth v0.2"
```

Desde la versión siguiente a la v0.2, el entrenamiento también hace un examen con 24 documentos de validación cada 100 pasos (`--exam-size`, `--exam-every`) y la lectura final cuenta los documentos terminados. El examen mide el error de predicción, no los campos correctos: sirve para ver si el modelo deja de mejorar, no como resultado.

## Entrenar en Google Colab

[run_colab_session.py](colab/run_colab_session.py) entrena con una GPU, guarda dos copias alternas del avance y continúa desde la más reciente si la máquina se corta. Con `--minutes 15` hace una prueba corta, dice cuánto falta y esos pasos ya cuentan.

```bash
python model/colab/run_colab_session.py DATOS/manifest.jsonl CARPETA_DE_COPIAS --minutes 15
python model/colab/run_colab_session.py DATOS/manifest.jsonl CARPETA_DE_COPIAS
```

Las copias se pierden con la máquina si no se guardan fuera de ella.
