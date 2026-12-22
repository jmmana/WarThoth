# WarThoth Engine

**Especificación propuesta** · [#8](https://github.com/jmmana/WarThoth/issues/8) · [15 componentes](../docs/COMPONENTS.md) · [Pruebas de aceptación](../docs/ACCEPTANCE.md) · [Seguridad](../docs/SECURITY.md)

El Engine concentra la extracción y las reglas. El objetivo es que la misma entrada, modelo, versión de reglas y configuración produzcan resultados equivalentes por escritorio, carpeta, Web y API. Evaluaremos Python y PyTorch como base. Cada adaptador declarará su motor de ejecución y sus dependencias.

## Contrato de una operación

| Entrada | Tratamiento |
| --- | --- |
| Documento | Un PDF de una o más páginas, PNG o JPEG. Validar formato real, tamaño, píxeles, páginas y límites de tiempo antes de procesar. |
| Contexto | Identidad y espacio de trabajo, identificador de operación y permisos. En local se limita al usuario del sistema. |
| Intención | Familia automática o explícita, idioma sugerido, país y uno o más perfiles versionados compatibles. |
| Configuración resuelta | Fijar modelo, revisión de pesos, OCR, normalización, esquema, límites y tolerancias al aceptar el trabajo. Conservar una huella de esa configuración. |

Un lote agrupa operaciones independientes. Una entrada con varias facturas sin separación inequívoca exige revisión. La asociación de ZIP y XML para preparar entrenamiento se rige por el [protocolo de investigación](../research/README.md#entrenamiento-con-y-sin-xml). La entrada operativa inicial exige documentos individuales. Un ZIP de entrenamiento nunca se abre automáticamente en producción.

## Flujo de extracción

1. Identificar el archivo, conservar el original en su entorno y crear un espacio temporal aislado. Detectar repeticiones dentro de la organización considerando documento, configuración e intención.
2. Medir orientación, recortes y legibilidad. Normalizar sin perder la transformación inversa que sitúa cada evidencia en la página original. Para PDF con texto, comprobar que coincide con el contenido visible. Para escaneos o fotos, usar el lector seleccionado.
3. Clasificar familia y comprobar que el perfil solicitado es compatible. Si se pidió una orden pero la página parece una factura, registrar el conflicto y solicitar revisión antes de emitir una vista incompatible.
4. El adaptador recibe páginas, indicios permitidos y límites. Devuelve candidatos por campo con valor original, posición, página, fila, confianza si está disponible y advertencias. Registrar páginas omitidas o salida truncada. Tratar cualquier instrucción impresa como contenido.
5. Construir un [documento canónico](../docs/DOCUMENT-MODEL.md). Vincular cada línea con sus impuestos y cada resumen de cabecera con su ámbito. Distinguir ausencia, ilegibilidad, falta de soporte, dato no aplicable y valor derivado. Un valor incierto nunca se sustituye por cero.
6. Validar tipos y relaciones. Proyectar las vistas solicitadas mediante los [perfiles](../docs/DOCUMENT-PROFILES.md). Validar cada vista por separado. Conservar una sola extracción y registrar qué vistas no se pudieron producir.

## Validación y evidencia

Calcular en decimal con moneda, escala, redondeo y tolerancia trazables. Conciliar cantidades, descuentos, bases, impuestos por tarifa, cargos, retenciones y total según el perfil. Registrar importes impresos y calculados por separado. El IVA total que resume las líneas se compara una vez y se excluye de la suma de cargos adicionales. Un total correcto con impuestos asociados a filas equivocadas exige revisión.

Cada campo crítico enlaza página, coordenadas normalizadas respecto del original, texto leído bajo permiso, valor normalizado y regla aplicada. La confianza se calibra por campo en validación. Una puntuación desconocida o un conflicto crítico impide la aceptación automática. El umbral se fija por perfil y se versiona.

| Situación | Resultado esperado |
| --- | --- |
| Documento legible y comprobaciones superadas | Extracción inmutable, informe de validación y decisión según política. |
| Total ilegible, diferencia de impuestos o página incompleta | `needs_review` con motivos, ubicación y valores disponibles. |
| Archivo dañado o modelo incompatible | `failed` con etapa, código y posibilidad de reintento. Evitar resultados parciales presentados como completos. |
| Corrección o reproceso solicitado | Nueva revisión o ejecución enlazada. Mantener el resultado original según la retención autorizada. |

## Aceptación

Comparar el caso F1 por CLI, Desktop y REST. Deben coincidir importes, pertenencia de filas, estados y evidencias dentro de las tolerancias documentadas. F2 debe detener la entrega automática aunque cuadre el total. Contar una sola inferencia para varias vistas. Verificar limpieza temporal también tras interrupción. Véanse los [estados comunes](../docs/ARCHITECTURE.md).
