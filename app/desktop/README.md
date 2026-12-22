# WarThoth Desktop

**Especificación propuesta** · [#25](https://github.com/jmmana/WarThoth/issues/25) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

La experiencia prevista para **Windows, macOS y Linux** es instalar WarThoth, elegir un modelo y procesar documentos sin conexión. La aplicación incluirá el motor de inferencia, sus dependencias y los recursos de interfaz. El usuario no tendrá que instalar Python, Ollama, Docker ni un servidor de base de datos por separado.

## Instalación y primera apertura

1. Elegir un instalador compatible con sistema y arquitectura. Mostrar editor, versión, procedencia, espacio previsto y verificación de integridad. Las combinaciones compatibles se confirmarán en máquinas limpias.
2. Arrancar la interfaz y el Engine local como proceso privado con permisos del usuario. Proponemos Tauri, TypeScript, WarUI y SQLite para el catálogo y los trabajos. Evaluar el [empaquetado de binarios](https://v2.tauri.app/develop/sidecar/) y la [distribución por plataforma](https://v2.tauri.app/distribute/). Incluir las dependencias redistribuibles y documentar cualquier requisito del sistema operativo antes de ofrecer un instalador.
3. Detectar localmente CPU, memoria disponible, disco, arquitectura y aceleradores utilizables por el motor. Mostrar qué se detectó y por qué se recomienda una variante. Ofrecer volver a comprobarlo si el controlador cambia.
4. Abrir el [administrador de modelos](../../docs/components/MODELS.md). Confirmar tamaño, licencia y origen antes de descargar. Para redes aisladas, importar un paquete completo verificado desde un medio autorizado.
5. Ejecutar una prueba con una factura ficticia incluida. Si funciona, permitir abrir un documento, soltar una carpeta o configurar vigilancia. Sin modelo utilizable mostrar instrucciones de recuperación y conservar la cola.

## Uso cotidiano

| Pantalla | Comportamiento local |
| --- | --- |
| Inicio | Mostrar modelo activo, dispositivo de ejecución, estado sin conexión, espacio libre y últimos trabajos del usuario. |
| Procesar | Arrastrar PDF o fotos, elegir perfiles y revisar el destino. La aplicación solo accede a los archivos o carpetas concedidos. |
| Revisión | Usar el mismo visor de Web con zoom, evidencia, edición, validación y comparación de versiones. Guardar en el equipo. |
| Carpetas | Elegir entrada y destinos separados, pausar la vigilancia y reanudar según las [reglas de lotes](../../docs/components/CLI.md). |
| Configuración | Gestionar modelos, tamaño de caché, conservación, exportación, actualizaciones y diagnóstico sin contenido privado. |

## Qué puede salir del equipo

El modo local ejecuta la inferencia, revisión y exportación dentro del equipo. Con todos los recursos instalados, debe funcionar con salida de red bloqueada. Las descargas manuales de modelos y actualizaciones pueden contactar el origen elegido y exponen metadatos normales de conexión. Nunca adjuntar imágenes, resultados ni características del equipo a esas peticiones. La telemetría, sincronización y envío de correcciones estarán desactivados por defecto.

Una conexión empresarial opcional requiere acción explícita, identidad, servidor visible y confirmación del destino antes de transferir documentos. Un fallo local nunca provoca envío automático a otra máquina. Mantener separados historial local, cuentas empresariales y credenciales del sistema. En modo aislado desactivar las comprobaciones de red.

## Entrega y recuperación

| Sistema objetivo | Candidato de distribución y prueba |
| --- | --- |
| Windows | Instalador firmado. Probar permisos de usuario, rutas con espacios, reinicio y retirada. |
| macOS | Aplicación firmada y notarizada. Verificar el paquete para cada arquitectura anunciada y permisos de archivos. |
| Linux | Evaluar AppImage y paquete compatible con las distribuciones seleccionadas. Comprobar dependencias gráficas y modo CPU. |

Separar actualizaciones de la aplicación y los pesos. Respaldar el catálogo antes de migrarlo. Si falla la actualización, recuperar binario y esquema compatibles. Ante un cierre inesperado, reconstruir trabajos pendientes sin sobrescribir exportaciones. Al desinstalar, ofrecer conservar o borrar modelos e historial, explicando qué archivos exportados quedan fuera.

## Aceptación

En cada plataforma anunciada usar un usuario nuevo sin herramientas de desarrollo. Probar instalación, importación aislada, F1 sin red, F2 con revisión, reinicio durante un lote y retorno a la versión anterior. Registrar sistema, arquitectura, dependencias, dispositivo y memoria máxima. Publicar solo combinaciones verificadas.
