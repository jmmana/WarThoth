# WarThoth · Guía de los 15 componentes

[Inicio](../README.md) · [English overview](../README.en.md#product-components) · [Arquitectura](ARCHITECTURE.md) · [Pruebas de aceptación](ACCEPTANCE.md) · [Épica #24](https://github.com/jmmana/WarThoth/issues/24)

**En planificación.** Este catálogo describe el comportamiento esperado y cómo comprobarlo. Las interfaces, las rutas REST y los nombres de operaciones son propuestas. Todavía no hay instaladores, paquetes, servicio público ni modelos propios disponibles.

## Elegir el recorrido

| Si quieres… | Empieza aquí | Dónde se procesaría el archivo |
| --- | --- | --- |
| Leer una factura sin conexión | [Desktop](../app/desktop/README.md) y [modelos](components/MODELS.md) | En el equipo, después de instalar o importar los recursos. |
| Procesar carpetas de un sistema contable | [CLI y vigilancia](components/CLI.md) | En el equipo o en el servidor configurado expresamente. |
| Repartir correcciones entre varias personas | [Web](../app/web/README.md) y [despliegue](components/DEPLOYMENT.md) | En el servidor de la organización. |
| Integrar un ERP, un robot o un agente | [API](../api/README.md), [SDK](components/SDK.md) y [MCP](components/MCP.md) | En el destino autorizado. El cliente recibe solo el alcance permitido. |
| Entender el producto antes de instalarlo | [Playground](components/PLAYGROUND.md) | En una demostración aislada con ejemplos ficticios del catálogo. |

## Especificaciones

| N.º | Componente | Función principal | Seguimiento |
| --- | --- | --- | --- |
| 01 | [WarThoth Engine](../engine/README.md) | Decidir qué campos se pueden entregar y cuáles revisar | [#8](https://github.com/jmmana/WarThoth/issues/8) |
| 02 | [API REST](../api/README.md) | Procesar un documento o un lote desde otro sistema | [#5](https://github.com/jmmana/WarThoth/issues/5) |
| 03 | [WarThoth Web](../app/web/README.md) | Distribuir revisiones y aprobar en equipo | [#14](https://github.com/jmmana/WarThoth/issues/14) |
| 04 | [WarThoth Desktop](../app/desktop/README.md) | Instalar y procesar sin conexión en Windows, macOS y Linux | [#25](https://github.com/jmmana/WarThoth/issues/25) |
| 05 | [CLI y carpetas](components/CLI.md) | Automatizar entradas, lotes y recuperación de fallos | [#9](https://github.com/jmmana/WarThoth/issues/9) |
| 06 | [SDK Python, .NET y JavaScript](components/SDK.md) | Obtener el mismo resultado desde tres lenguajes | [#26](https://github.com/jmmana/WarThoth/issues/26) |
| 07 | [Docker y despliegue empresarial](components/DEPLOYMENT.md) | Operar, aislar, actualizar y restaurar el servicio | [#27](https://github.com/jmmana/WarThoth/issues/27) |
| 08 | [Servidor MCP](components/MCP.md) | Consultar documentos desde un agente con permisos mínimos | [#28](https://github.com/jmmana/WarThoth/issues/28) |
| 09 | [Webhooks y notificaciones](components/NOTIFICATIONS.md) | Recibir cambios de estado sin duplicar acciones | [#29](https://github.com/jmmana/WarThoth/issues/29) |
| 10 | [Administrador de modelos](components/MODELS.md) | Seleccionar, verificar y revertir pesos locales | [#30](https://github.com/jmmana/WarThoth/issues/30) |
| 11 | [UiPath, Excel y Power BI](components/INTEGRATIONS.md) | Automatizar y analizar sin duplicar importes | [#31](https://github.com/jmmana/WarThoth/issues/31) |
| 12 | [Editor visual de JSON](components/EDITOR.md) | Diseñar y publicar perfiles sin volver a extraer | [#32](https://github.com/jmmana/WarThoth/issues/32) |
| 13 | [Aprendizaje mediante correcciones](components/CORRECTIONS.md) | Convertir ejemplos autorizados en experimentos auditables | [#33](https://github.com/jmmana/WarThoth/issues/33) |
| 14 | [Playground público](components/PLAYGROUND.md) | Probar casos ficticios sin exponer documentos privados | [#34](https://github.com/jmmana/WarThoth/issues/34) |
| 15 | [PyPI, NuGet, npm y Hugging Face](components/DISTRIBUTION.md) | Distribuir clientes y pesos con versiones compatibles | [#35](https://github.com/jmmana/WarThoth/issues/35) |

## Una factura de principio a fin

La factura ficticia [F1](ACCEPTANCE.md) tiene dos líneas y dos tarifas de IVA. En [F2](ACCEPTANCE.md) los importes de impuesto se asignan a líneas equivocadas. El total sigue cuadrando. Este recorrido comprueba que el sistema detecte el error antes de que llegue al ERP.

~~~mermaid
flowchart TD
    A["Archivo local o carga autorizada"] --> B["Engine en el entorno elegido"]
    B --> C["Documento canónico y evidencias"]
    C --> D{"¿Cumple reglas y política de entrega?"}
    D -->|Sí| E["Revisión habilitada para entrega"]
    D -->|Requiere revisión| F["Revisar el original en Web o Desktop"]
    F --> G["Guardar cambios y validar de nuevo"]
    G --> H{"¿Se aprueba esta revisión?"}
    H -->|Sí| E
    H -->|Pendiente| F
    E --> I["Exportar el perfil o avisar a la integración"]
~~~

- El Engine conserva lo que leyó y lo que calculó. Cambiar el perfil JSON reutiliza la misma extracción.
- Web y Desktop guardan las correcciones en revisiones trazables. Procesar, validar, aprobar, entregar y autorizar entrenamiento son decisiones distintas.
- Una entrega enlaza destino, documento y revisión. Un reintento recupera el trabajo o acuse anterior. Una modificación posterior requiere conciliación.
- Las credenciales, los documentos privados y los pesos restringidos permanecen en su entorno autorizado. La [línea abierta de investigación](../research/README.md) se mantiene independiente.

## Decisiones técnicas por validar

| Área | Propuesta | Evidencia que se necesita |
| --- | --- | --- |
| Extracción | Python, PyTorch y adaptadores de inferencia | Exactitud por campo, filas e impuestos, memoria y tiempo por documento. |
| API | FastAPI y contrato OpenAPI | Equivalencia de clientes, control de acceso y recuperación de solicitudes. |
| Interfaces | TypeScript y WarUI compartidos, Tauri para escritorio | Instalación limpia por plataforma, accesibilidad y procesamiento sin red. |
| Persistencia | SQLite local y PostgreSQL empresarial con almacenamiento de archivos separado | Aislamiento, concurrencia, migración, retención y restauración. |
| Distribución | Instaladores, contenedores, paquetes de clientes y pesos por revisión | Compatibilidad, licencias, integridad y retorno a una combinación estable. |

## Orden de trabajo propuesto

1. Fijar perfiles, estados, permisos, errores y ejemplos de referencia. Validar primero factura y orden de compra.
2. Comprobar la ruta local con Engine, administrador de modelos, Desktop y carpeta. Registrar por separado el rendimiento del modelo.
3. Comprobar la ruta de equipo con REST, Web, revisión, editor y despliegue. Usar las mismas pruebas de entrada y salida.
4. Verificar clientes, permisos de agentes, notificaciones y entrega a sistemas externos. Revisar el circuito voluntario de correcciones antes de reutilizar datos.
5. Preparar los materiales de demostración, instaladores y paquetes autorizados. Distinguir las pruebas de producto de las [mediciones científicas](BENCHMARK.md).

Este orden expresa dependencias de diseño. La [hoja de ruta](ROADMAP.md) y las tareas de cada área registrarán qué se ha verificado.
