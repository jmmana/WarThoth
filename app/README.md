# WarThoth App

**Diseño propuesto** · [Índice del producto](../docs/COMPONENTS.md) · [English overview](../README.en.md)

Una misma experiencia de revisión para dos entornos. Se propone compartir el visor, las tablas de líneas e impuestos, el historial, el [editor visual](../docs/components/EDITOR.md) y los mensajes en español e inglés mediante TypeScript y WarUI.

| Decisión | [Web](web/README.md) | [Desktop](desktop/README.md) |
| --- | --- | --- |
| Uso principal | Revisión colaborativa | Archivos y carpetas del equipo |
| Procesamiento | API y servidor elegidos por la organización | Engine empaquetado en Windows, macOS y Linux |
| Identidad | Sesión, organización y permisos | Usuario local con opción de conexión explícita |
| Modelos | Catálogo administrado en el servidor | [Gestor local](../docs/components/MODELS.md) con descarga o importación sin conexión |
| Almacenamiento | Repositorio privado del espacio de trabajo | Catálogo local y ubicaciones elegidas por el usuario |
| Desconexión | Consultar el estado tras recuperar la sesión | Seguir procesando con los recursos ya instalados |

## Revisión compartida

Cargar o seleccionar un lote, ver familia y perfil, contrastar original y JSON, localizar advertencias en el documento, corregir campos, repetir la validación y aprobar una revisión exacta. Registrar autor e historial. Mantener las [correcciones para entrenamiento](../docs/components/CORRECTIONS.md) bajo autorización independiente. El [Engine](../engine/README.md) es responsable de extraer y validar.

El alcance de la aplicación cubre Web y escritorio. Las aplicaciones móviles quedan fuera del plan. El [Playground público](../docs/components/PLAYGROUND.md) tiene un catálogo ficticio y una política de datos separada.
