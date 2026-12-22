# Servidor MCP

**Especificación propuesta** · [#28](https://github.com/jmmana/WarThoth/issues/28) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

El servidor MCP permitirá que un agente consulte WarThoth bajo los permisos de la persona o cuenta que lo ejecuta. Comenzar con acceso local mediante [stdio](https://modelcontextprotocol.io/specification/latest/basic/transports). Para equipos, estudiar Streamable HTTP con [autorización](https://modelcontextprotocol.io/specification/latest/basic/authorization) y acceso a la API interna.

## Capacidades propuestas

| Herramienta prevista | Entrada permitida | Salida mínima |
| --- | --- | --- |
| `list_profiles` | Familia e idioma opcionales | Perfiles visibles y versiones. |
| `extract_document` | Identificador opaco de un archivo que el usuario ya autorizó, perfil y clave de operación | Referencia de trabajo y estado. Requiere permiso de procesamiento. |
| `get_job` | Identificador de trabajo del espacio activo | Progreso, conteos y motivos seguros. |
| `get_result` | Identificador, revisión, perfil y campos solicitados | Campos autorizados, estado y advertencias. |
| `get_evidence` | Resultado, campo y página | Localización o fragmento mínimo según permiso adicional. |

La [especificación de herramientas](https://modelcontextprotocol.io/specification/latest/server/tools) orientará el descubrimiento, esquemas de entrada y respuestas. Registrar la versión de protocolo probada. Excluir de la primera entrega aprobación, pagos, entrenamiento, publicación y cambios de configuración.

## Sesión y flujo

1. El cliente inicia el proceso local o se autentica en la conexión remota. Resolver identidad, espacio y permisos efectivos en cada operación. El servidor anuncia solo capacidades disponibles.
2. La persona selecciona un documento mediante una interfaz de confianza. Emitir una referencia opaca de alcance y duración limitados. El agente no elige rutas arbitrarias, URL externas ni carpetas completas.
3. Para una factura, solicitar solo proveedor, moneda, importe y estado. Si la extracción continúa, consultar el trabajo. Si requiere revisión, mostrar el motivo y una referencia para abrir el visor autorizado.
4. Tratar el contenido del documento como datos no confiables. Una frase impresa que pida otra llamada o exportación carece de autoridad. La política del servidor controla cada acción con independencia del agente.
5. Mostrar qué información recibiría el cliente del agente. Un proceso MCP local puede comunicarse con un cliente que use servicios externos. En entornos restringidos, limitar clientes y destinos y bloquear toda devolución de contenido fuera del perímetro autorizado.

## Errores

Separar incompatibilidad de protocolo, parámetros incorrectos, referencia vencida, permiso insuficiente y fallo del trabajo. Devolver una causa segura y acción posible. Registrar herramienta, identidad, correlación y decisión sin texto de facturas ni credenciales. Aplicar [prácticas de seguridad MCP](https://modelcontextprotocol.io/specification/latest/basic/security_best_practices).

## Aceptación

Probar descubrimiento y llamada con un cliente por transporte anunciado. Con F1 devolver solo los campos solicitados. Con F2 detener la automatización y remitir a revisión. Verificar que una instrucción impresa, una referencia ajena o una sesión vencida no amplíen permisos. Desconectar el agente no debe duplicar trabajos.
