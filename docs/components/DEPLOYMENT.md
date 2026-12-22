# Docker y despliegue empresarial

**Especificación propuesta** · [#27](https://github.com/jmmana/WarThoth/issues/27) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

El objetivo es que una organización opere WarThoth en su propia infraestructura. Desktop tendrá instalación independiente. Docker se propone para el servicio compartido y para pruebas repetibles del conjunto.

## Topologías previstas

| Entorno | Componentes y límites |
| --- | --- |
| Servidor de evaluación | Despliegue Compose en un host, punto de entrada privado, Web, API, trabajador y almacenamiento persistente. Ejecutar ejemplos sintéticos antes de habilitar documentos reales. |
| Empresa | Entrada TLS, identidad corporativa, API replicable, cola persistente, trabajadores por capacidad CPU o GPU, PostgreSQL para metadatos y almacenamiento de objetos privado para archivos. |
| Red aislada | Importar imágenes y paquetes de modelos verificados mediante un canal interno. Bloquear salidas de red. Deshabilitar descargas externas y destinos de eventos no aprobados. |

## Puesta en marcha

1. Inventariar arquitectura, aceleradores, disco y memoria. Fijar revisiones compatibles de imágenes, migraciones, modelos, perfiles y configuración. Preparar un plan de retorno antes de modificar datos.
2. Crear cuentas de servicio por función. Montar secretos con acceso limitado siguiendo la [guía de Docker](https://docs.docker.com/compose/how-tos/use-secrets/). Separar volúmenes de modelos, archivos, temporales, copias y metadatos. Ejecutar con privilegios mínimos y pesos de solo lectura.
3. Configurar identidad, asignación de espacios, almacenamiento cifrado, política de conservación y registros sin contenido. Exponer únicamente la entrada autorizada. Restringir los trabajadores a los objetos del trabajo recibido.
4. Verificar conectividad interna, migraciones y prueba de lectura del modelo. Distinguir proceso vivo, servicio preparado para aceptar trabajos y trabajador capaz de inferir. Si falta el modelo, rechazar nuevas cargas afectadas con causa recuperable.
5. Pasar F1 y F2, comprobar aislamiento y validar un ciclo de copia y restauración. Registrar versiones y responsables de operación antes de abrir el servicio.

## Operación diaria

Medir antigüedad y tamaño de cola, tiempo por página, p95 por documento, saturación, RAM, VRAM, disco, errores, revisión y eventos pendientes. Usar identificadores opacos en trazas. Definir alertas y presupuesto de concurrencia por organización a partir de las pruebas de carga. Aplicar contrapresión con capacidad agotada.

El trabajador reserva un elemento con vencimiento y confirma el resultado persistido antes de liberar la reserva. Una caída puede provocar una nueva entrega. La escritura debe ser idempotente y los reintentos agotados pasan a cuarentena. Una notificación fallida se reintenta separadamente.

## Recuperación y actualizaciones

| Incidente | Procedimiento y comprobación |
| --- | --- |
| Memoria agotada | Detener nuevas reservas en ese trabajador, liberar recursos y revisar lote o resolución. Cualquier cambio de modelo requiere una configuración nueva registrada. |
| Almacenamiento no disponible | Frenar admisión, conservar trabajos ya confirmados y reconciliar cola, archivos y metadatos al recuperar. |
| Revisión defectuosa | Drenar trabajadores, activar una versión compatible anterior, comprobar perfiles y reprocesar solo elementos identificados y autorizados. |
| Pérdida de host | Restaurar metadatos y objetos del mismo punto de recuperación, verificar integridad y reaplicar solicitudes de borrado pendientes antes de dar acceso. |

## Aceptación

Antes de producción acordar ventanas de mantenimiento, pérdida máxima de datos y tiempo objetivo de recuperación. Hacer una restauración en entorno aislado y comparar los objetivos con tiempos medidos. Probar que una organización no vea los documentos ni los eventos de otra. Los resultados de rendimiento se registran en el [benchmark](../../docs/BENCHMARK.md).
