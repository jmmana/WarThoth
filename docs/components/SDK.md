# SDK Python, .NET y JavaScript

**Especificación propuesta** · [#26](https://github.com/jmmana/WarThoth/issues/26) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

Los tres SDK serán clientes de la [API versionada](../../api/README.md). La propuesta separa la instalación ligera del cliente de la ejecución local con pesos. En Python se evaluará además una distribución independiente para integrar el Engine en el mismo proceso.

## Superficie compartida

| Operación | Contrato |
| --- | --- |
| Consultar capacidades | Leer versión, perfiles y límites antes de enviar archivos. Explicar incompatibilidad sin modificar la solicitud. |
| Extraer | Aceptar flujo, archivo elegido o bytes dentro de los límites. Devolver resultado inmediato o identificador consultable. |
| Gestionar lote | Enviar referencias de cliente, consultar con cursor, esperar con plazo, reanudar consulta y solicitar cancelación explícita. |
| Recuperar resultado | Seleccionar perfil y revisión. Recuperar evidencias solo con permiso. Mostrar validación y decisión por separado. |
| Revisar | Crear revisión sobre versión conocida. Aprobar solo con autoridad explícita y sin conflictos pendientes. |

El consumidor configura servidor, credenciales, plazos y política de reintentos. Mantener el destino visible. Transportar identificadores como texto para conservar ceros iniciales. Preservar la precisión decimal y la moneda mediante una representación exacta documentada. Devolver valor original, estado y referencia de evidencia sin convertir un campo ilegible en cero.

## Experiencia por lenguaje

| Cliente | Integración propuesta | Prueba particular |
| --- | --- | --- |
| Python en PyPI | Interfaces síncrona y asíncrona, archivos y flujos. Dependencias de inferencia solo en la opción local. | Consultar un lote interrumpido desde otro proceso sin instalar pesos en el cliente REST. |
| .NET en NuGet | Cliente inyectable con HttpClient, operaciones asíncronas, Stream y CancellationToken. | Cancelar la espera sin perder el identificador del trabajo. Verificar importes con decimal y fechas sin conversión regional implícita. |
| JavaScript en npm | Tipos TypeScript, promesas, AbortSignal y flujos en Node. En navegador usar sesión autorizada y archivos elegidos por la persona. | Conservar identificadores largos y decimales sin redondeo binario. Evitar secretos permanentes en el paquete del navegador. |

## Errores y compatibilidad

Exponer categoría de error, código de servicio, identificador de solicitud y posibilidad de reintento. Distinguir fallo de transporte, autenticación, cuota, incompatibilidad, conflicto y revisión requerida. No repetir una escritura con clave nueva tras perder la respuesta. Cancelar la espera del cliente no cancela el trabajo remoto. El método de cancelación lo solicita al servidor y confirma el estado.

Generar una matriz por versión del SDK, versión mayor de API, perfiles compatibles, plataforma y entorno probado. Aceptar campos nuevos opcionales y conservar estados desconocidos para diagnóstico seguro. Bloquear decisiones automáticas ante estados no reconocidos.

## Aceptación

Reproducir F1, F2 y el lote mixto desde los tres clientes. Comparar documento normalizado, filas, perfiles, estados y códigos con REST, excluyendo marcas temporales y claves efímeras. Probar cuota, archivo grande, conflicto y pérdida de conexión. Los ejemplos de instalación pertenecerán a la [guía de distribución](DISTRIBUTION.md) tras validar los paquetes.
