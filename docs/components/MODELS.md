# Administrador de modelos

**Especificación propuesta** · [#30](https://github.com/jmmana/WarThoth/issues/30) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

El administrador será la pantalla para **elegir, descargar, importar, activar y retirar** modelos. En Desktop opera sobre el equipo del usuario. En Web, el operador autorizado administra el catálogo del servidor. El navegador de un revisor no necesita los pesos.

[Conexión con Hugging Face, permisos y revisión del modelo](../HUGGING-FACE.md)

## Catálogo y recomendación

| Variante prevista | Cuándo ofrecerla si está publicada | Condición que comprobar |
| --- | --- | --- |
| WarThoth Nano | Equipos limitados o sin GPU dedicada | Pruebas en CPU con límites de memoria y cobertura mínima documentados. |
| WarThoth 0.9B | Primer objetivo de uso local | Equilibrio medido entre calidad, memoria y tiempo por documento. |
| WarThoth 2B | Tablas complejas o multipágina | Mejora demostrada en filas completas para esa carga de trabajo. |
| WarThoth 4B | Casos con impuestos y retenciones complejos | Reducción comprobada del riesgo crítico y recursos suficientes. |

Estas son [propuestas](../../model/README.md). Una ficha sin archivos publicados solo puede aparecer como planificada. Los botones de instalación requieren una revisión disponible, permisos de uso y una configuración compatible. No calcular el tamaño de descarga a partir del nombre.

1. Leer en el equipo arquitectura, CPU, RAM libre, acelerador, controlador, VRAM o memoria compartida y espacio disponible. No sumar dos veces la memoria unificada. Evitar transmitir el inventario. Permitir detección manual si faltan datos.
2. Filtrar por versión de Engine, sistema, arquitectura, representación numérica, backend probado, idioma y familia documental. Si solo es viable CPU, mostrar los resultados medidos en CPU. Distinguir incompatibilidad de ausencia de pruebas.
3. Comparar el pico medido para resolución, páginas y concurrencia previstas con el presupuesto disponible. Reservar espacio para descarga temporal, instalación, dependencias y versión de retorno. Separar la descarga en disco de RAM y VRAM en ejecución.
4. Mostrar nombre, editor, revisión, licencia, fuente, bytes pendientes, requisitos de memoria, base, limitaciones, fecha de prueba y motivo de la sugerencia. El usuario decide. Si nada encaja, mantener la cola detenida y explicar qué falta.

## De la publicación a la primera lectura

El equipo de publicación preparará un manifiesto versionado según la [guía de distribución](DISTRIBUTION.md). Debe incluir archivos, longitudes, huellas de integridad, autenticidad verificable del editor, versión mínima del motor y dependencias exactas. Incluir configuración, procesador, vocabulario y preprocesamiento exigidos por el modelo. Un adaptador necesita la revisión exacta de su base y permisos compatibles.

| Fase | Acción y recuperación |
| --- | --- |
| Obtener | Descargar desde [Hugging Face](https://huggingface.co/docs/huggingface_hub/en/guides/download) con revisión fijada, repositorio interno o paquete local completo. Mostrar progreso y permitir pausa. |
| Reanudar | Confirmar que versión y contenido parcial corresponden al mismo manifiesto. Si cambiaron, reiniciar la parte afectada. |
| Verificar | Comprobar editor, integridad, licencia, inventario y compatibilidad. Rechazar archivos inesperados y código remoto. Aislar descargas inválidas sin sustituir la versión activa. |
| Probar | Cargar en un proceso aislado y extraer el documento ficticio de control. Verificar salida, impuestos y memoria. Si falla, ofrecer diagnóstico y restaurar la selección anterior. |
| Activar | Cambiar de versión de forma atómica para trabajos nuevos. Cada trabajo iniciado conserva su revisión. Registrar versión y dispositivo reales en el resultado. |
| Actualizar o volver | Comparar cambios de licencia, perfiles, calidad y recursos antes de aceptar. Conservar una revisión estable para revertir y permitir fijar versiones. |
| Retirar | Comprobar uso por trabajos y adaptadores, pedir confirmación y eliminar únicamente componentes sin referencias. Conservar historial y exportaciones. |

En la interfaz, distinguir las versiones disponibles, en descarga, pausadas, en verificación, instaladas, activas e incompatibles. Mostrar el motivo y una acción de recuperación ante error. Una descarga completa que aún no se haya verificado permanece inactiva.

## Sin conexión y con otros motores

El paquete para redes aisladas incluirá manifiesto, pesos y todas las dependencias autorizadas. Validarlo sin conexión con la misma política de confianza. Después de instalarlo, el arranque y el procesamiento local deben funcionar sin consultar Internet. Nunca sustituir una descarga fallida por inferencia remota.

**Ollama será una integración opcional en estudio.** Antes de anunciarla, comprobar la [compatibilidad de importación](https://docs.ollama.com/import), el procesador visual, la plantilla de entrada, la salida estructurada y la paridad de evidencia para cada variante. Mantener el motor integrado como ruta predeterminada. Un entorno externo requiere selección y destino explícitos.

## Aceptación

Probar un equipo con CPU, otro con aceleración compatible y uno con recursos insuficientes. Interrumpir la descarga, rechazar un archivo alterado, importar sin red, simular una base ausente, cambiar de versión durante un lote y volver a la anterior. Confirmar que no se suben documentos ni se pierden trabajos. Vincular cada combinación probada a su [ficha de modelo](../../docs/MODEL-CARD.md).
