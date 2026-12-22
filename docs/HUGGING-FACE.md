# Cómo se conectará WarThoth con Hugging Face

[Inicio](../README.md) · [English overview](../README.en.md#hugging-face) · [Administrador de modelos](components/MODELS.md) · [Seguimiento #35](https://github.com/jmmana/WarThoth/issues/35)

**Estado actual · Diseño de distribución.** WarThoth todavía no publica pesos. El identificador del repositorio del modelo, su revisión y la licencia de distribución se confirmarán antes de anunciar una descarga. La automatización de la portada de GitHub solo genera recursos visuales.

## Qué se conecta con qué

| Lugar | Función prevista | Qué recibe |
| --- | --- | --- |
| GitHub | Contrato JSON, configuración de la distribución y registro de resultados | Documentación, enlaces a versiones verificadas y evidencia autorizada |
| Kaggle | Experimentos reproducibles de la línea abierta | Datos ficticios independientes o autorizados expresamente para ese entorno |
| Hugging Face Hub | Distribución de pesos y documentación de cada variante | Archivos de inferencia autorizados y ficha del modelo |
| Desktop o servidor de la empresa | Instalación y ejecución del modelo | Una versión compatible y los archivos que el usuario decida procesar |

~~~mermaid
flowchart TD
    A["Kaggle · datos públicos autorizados"] --> B["Evaluación y revisión de licencia"]
    B -->|Versión aprobada| C["Hugging Face Hub"]
    B -->|Falta evidencia| D["Mantener fuera del catálogo"]
    C -->|Pesos y configuración| E["Administrador de modelos"]
    G["GitHub · manifiesto de versión"] -->|Revisión y huellas esperadas| E
    E --> F{"¿Verificación correcta?"}
    F -->|Sí| H["Activar en el equipo"]
    F -->|No| I["Conservar versión anterior"]
~~~

El equipo que publique un modelo realizará la transferencia al Hub. La persona que instale Desktop solo tendrá que elegir una versión disponible o importar un paquete sin conexión. Las facturas se procesarán en el entorno elegido. Hugging Face no será el destino de una solicitud de extracción.

## 1. Preparar una versión en el Hub

1. **Elegir responsable y repositorio.** Confirmar el espacio de nombres de WarlockCode o del mantenedor y crear un [repositorio de tipo Model](https://huggingface.co/docs/hub/en/repositories-getting-started) por variante distribuible. Empezar con acceso restringido para revisar los archivos de la línea abierta. No trasladar pesos de procedencia restringida a este espacio.
2. **Revisar el origen.** Vincular el commit de entrenamiento, la revisión de la base, los derechos sobre etiquetas y modelos docentes, los permisos de distribución y las [ejecuciones del benchmark](../research/RESULTS.md). Excluir originales, imágenes de clientes, ejemplos privados, cachés, registros, secretos y derivados restringidos.
3. **Preparar el paquete.** Completar la [ficha de WarThoth](MODEL-CARD.md) y adaptarla al [README del modelo en el Hub](https://huggingface.co/docs/hub/en/models-cards). Documentar licencia real de los pesos, idiomas y familias comprobados, errores conocidos, requisitos y reproducción. Incluir un enlace de regreso al commit de GitHub y a las pruebas.
4. **Subir una lista explícita de archivos.** Usar el [mecanismo de carga del Hub](https://huggingface.co/docs/huggingface_hub/en/guides/upload) con una identidad autorizada. Revisar cada cambio antes de permitir acceso público. El acceso de escritura pertenece al responsable de distribución y queda fuera de Desktop, Web y los notebooks compartidos.
5. **Fijar una revisión.** Registrar el identificador real del modelo y el hash completo del commit del Hub. Probar esa revisión en un equipo limpio. Comprobar los permisos y la memoria, y ejecutar [F1 y F2](ACCEPTANCE.md) sin los modelos docentes. Para F2, inyectar la asociación errónea en el validador como indica la prueba.
6. **Habilitar la descarga.** Una vez autorizada la distribución, verificar la descarga con el nivel de acceso anunciado. Publicar en GitHub el manifiesto autenticado de la versión, los requisitos, el resultado de las pruebas y el enlace exacto a la ficha. Solo entonces habilitar la variante en el catálogo.

### Contenido mínimo por tipo de entrega

| Entrega | Archivos y comprobación |
| --- | --- |
| Modelo completo | Pesos en formato admitido, índice de fragmentos si aplica, configuración, procesador visual, vocabulario y plantilla de entrada cuando la arquitectura la requiera. |
| Adaptador | Pesos y configuración del adaptador junto con identificador, revisión, licencia y procedimiento de obtención de la base. Validar el conjunto antes de ofrecer instalación directa. |
| Ambas | Ficha de modelo, licencia, avisos de atribución, ejemplo ficticio comprobado y versiones de Engine y perfiles compatibles. |

La licencia del repositorio de GitHub y la licencia de cada conjunto de pesos se registran por separado. Si la base necesita autorización adicional, el instalador deberá advertirlo antes de descargar.

## 2. Registrar la conexión en GitHub

El contrato propuesto del catálogo se describe aquí para revisión. Los siguientes nombres son campos de diseño. No hay un archivo de producción ni identificadores activos.

| Dato propuesto | Valor o regla de validación |
| --- | --- |
| `source` y `repo_id` | Origen aprobado. Para el Hub, identificador real con propietario y nombre del modelo. |
| `revision` | Commit completo e inmutable de Hugging Face. Se excluyen ramas móviles como referencia final de instalación. |
| `variant`, `release`, `precision` | Variante confirmada, versión de entrega y representación numérica como datos independientes. |
| `files` | Lista cerrada de rutas relativas, tamaño en bytes y huella SHA-256 de cada archivo. Rechazar rutas fuera del paquete. |
| `base` | Datos equivalentes para la base cuando se entregue un adaptador. |
| `engine`, `platforms`, `requirements` | Motor compatible, sistemas probados, memoria medida, espacio temporal y recursos de ejecución. |
| `license`, `model_card`, `benchmark` | Condiciones de uso y enlaces verificables a la ficha, al commit de GitHub y a las pruebas. |
| `publisher` y firma del manifiesto | Verificar procedencia con una clave de confianza distribuida por un canal independiente del paquete. |

La [configuración del entorno](CONFIGURATION.md) determinará qué orígenes están autorizados. La revisión publicada enlazará con la [descarga por commit](https://huggingface.co/docs/huggingface_hub/en/guides/download). Las solicitudes de extracción seguirán registrando la versión exacta que intervino en cada resultado.

## 3. Instalar desde Desktop o desde un servidor

| Situación | Flujo esperado |
| --- | --- |
| Repositorio público de libre descarga | Elegir modelo, comprobar licencia y espacio, descargar sin credencial de publicación, verificar los archivos y realizar una prueba local. |
| Repositorio con acceso controlado | Mostrar los requisitos al usuario. Si se autoriza el acceso, usar un [token de lectura limitado](https://huggingface.co/docs/hub/en/security-tokens) en el almacén de credenciales del sistema o en el gestor de secretos del servidor. |
| Red aislada | Obtener en un equipo autorizado el paquete completo y el manifiesto verificado. Transferirlos por el medio permitido, repetir la verificación e instalar sin consultar el Hub. |
| Web de empresa | El operador instala los recursos en el servidor. El navegador del revisor trabaja con la API de la empresa. |

**Funcionamiento sin conexión.** Cargar únicamente los archivos locales ya verificados. Si se usa la biblioteca del Hub, su [modo sin conexión](https://huggingface.co/docs/huggingface_hub/en/package_reference/environment_variables) permite desactivar sus consultas de red. Comprobar además el funcionamiento de toda la aplicación con el tráfico de salida bloqueado. No enviar el documento a un servicio remoto si falta un archivo.

## 4. Aceptación y recuperación

- **Sin autorización o revisión ausente.** Explicar el problema sin revelar la credencial. No cambiar a la última revisión de forma silenciosa.
- **Descarga interrumpida.** Reanudar solo si coinciden manifiesto y revisión. Evitar que un paquete incompleto pase a estar activo.
- **Archivos alterados o incompatibles.** Bloquear la activación, conservar la versión estable y registrar el archivo afectado sin contenido del cliente.
- **Actualización durante un lote.** Mantener la revisión inicial de los trabajos en curso. Probar la versión nueva antes de activarla para trabajos futuros.
- **Regresión.** Retirar la recomendación, recuperar la última revisión compatible y conservar el historial de pruebas.

Documentar las pruebas [A1, A2 y A9](ACCEPTANCE.md) por plataforma y los defectos en [#30](https://github.com/jmmana/WarThoth/issues/30) y [#35](https://github.com/jmmana/WarThoth/issues/35). El primer lanzamiento seguirá pendiente hasta tener artefactos revisados y evidencia reproducible.
