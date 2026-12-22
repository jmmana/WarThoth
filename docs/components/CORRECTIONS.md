# Aprendizaje mediante correcciones

**Especificación propuesta** · [#33](https://github.com/jmmana/WarThoth/issues/33) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

Una corrección sirve primero para resolver el documento de la empresa. El aprendizaje será un proceso posterior, voluntario, versionado y sujeto a la [gobernanza de datos](../../docs/DATASET-GOVERNANCE.md). Corregir, aprobar, usar para entrenamiento y publicar son permisos independientes.

## Dos recorridos

| Etapa | Registro y responsable |
| --- | --- |
| Corregir en Web o Desktop | El revisor conserva el valor original, valor propuesto, campo, fila, evidencia, causa y versión leída. Guardar en su entorno autorizado. |
| Validar y decidir | El Engine vuelve a comprobar esquema e importes. El aprobador acepta o devuelve una revisión concreta. El documento puede quedar resuelto aunque nunca se use para aprender. |
| Autorizar uso adicional | El responsable de datos delimita organización, fuentes, operaciones, destino, vigencia y exclusiones. Mantener desactivada la reutilización por defecto. Mostrar qué información saldría del equipo si se propone transferirla. |
| Preparar candidatos | Separar errores de lectura, asociación, clasificación, normalización, regla fiscal y edición por conveniencia. Las modificaciones de negocio ajenas al texto visible no son etiquetas visuales. |
| Revisar etiquetas | Un anotador confirma la evidencia y otro resuelve ambigüedades. Registrar desacuerdos, excluir ejemplos inciertos y revisar una muestra de aciertos para reducir sesgo. |
| Evaluar | Crear una versión del conjunto y una ejecución reproducible. Comparar el modelo original y el ajustado antes de cualquier promoción. |

## Qué aprende el modelo

Si un revisor reasigna dos importes de IVA a sus filas correctas con soporte visible, el par de filas puede ser candidato. Si reemplaza una descripción del proveedor por el código interno del ERP, documentar una transformación en el [editor](EDITOR.md). Si cambia el total para cuadrar una orden sin respaldo en la factura, conservar la decisión operativa y excluirla del entrenamiento visual.

## Separación y control

Mantener juntos duplicados, representaciones y revisiones de una misma operación. Excluir del entrenamiento los documentos de prueba y sus correcciones. Muestrear por emisor, plantilla, idioma, país, tipo de captura y familia. Limitar formatos repetidos y conservar ejemplos de campos ausentes o ilegibles. Seguir el [protocolo de investigación](../../research/README.md).

Los datos restringidos y todos los pesos derivados permanecen dentro del entorno autorizado. La línea pública se prepara con fuentes independientes y permisos adecuados. El aprendizaje local no activa sincronización central. Ante retirada del permiso, bloquear usos posteriores, localizar derivados y revisar conjuntos y modelos afectados. El borrado de una fila no garantiza eliminar su influencia sobre pesos ya entrenados. Evaluar retirada o reentrenamiento según corresponda.

## Aceptación

Corregir F2 sin autorización adicional y comprobar que no se genera una muestra ni tráfico de entrenamiento. Con datos ficticios autorizados, reconstruir la procedencia de una etiqueta y comprobar que duplicados y pruebas reservadas quedan fuera. Registrar mejoras y regresiones por grupo, criterios de promoción y retorno. Ninguna corrección instala un modelo automáticamente.
