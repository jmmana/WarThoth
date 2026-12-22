# PyPI, NuGet, npm y Hugging Face

**Especificación propuesta** · [#35](https://github.com/jmmana/WarThoth/issues/35) · [15 componentes](../../docs/COMPONENTS.md) · [Pruebas de aceptación](../../docs/ACCEPTANCE.md) · [Seguridad](../../docs/SECURITY.md)

La entrega se planifica por artefacto. El repositorio documentará código, contratos y pruebas. Los clientes descargarán pesos por separado cuando el modo local los requiera. Los nombres de paquete, organizaciones, versiones y plataformas se confirmarán antes de publicar. Esta especificación no anuncia paquetes disponibles.

[Conexión con Hugging Face, permisos y revisión del modelo](../HUGGING-FACE.md)

## Canales y pruebas de instalación

| Canal | Artefacto propuesto | Comprobación previa |
| --- | --- | --- |
| [PyPI](https://packaging.python.org/en/latest/tutorials/packaging-projects/) | Cliente Python REST y, por separado, opción local con Engine y CLI | Instalar en entorno limpio, importar el cliente sin dependencias de GPU y comprobar la opción local sin red tras instalar sus recursos. |
| [NuGet](https://learn.microsoft.com/en-us/nuget/nuget-org/publish-a-package) | SDK .NET, tipos, documentación y símbolos permitidos | Restaurar en un proyecto limpio y comprobar flujos, cancelación, precisión decimal y compatibilidad por plataforma anunciada. |
| [npm](https://docs.npmjs.com/cli/commands/npm-publish/) | SDK JavaScript con tipos TypeScript | Verificar contenido, consumo en Node y navegador, tipos, errores y ausencia de credenciales incluidas. |
| [Hugging Face](https://huggingface.co/docs/hub/en/models-cards) | Revisión autorizada del modelo o adaptador, ficha, procesador y manifiesto | Descargar por revisión inmutable, verificar licencia, cargar sin docentes y reproducir una extracción de control. |
| GitHub Releases | Instaladores Desktop, sumas de integridad, notas y guía de migración | Comprobar firma e instalación limpia, versión anterior y desinstalación por sistema. |
| Registro de contenedores por elegir | Imágenes del servicio por arquitectura y capacidad | Desplegar por identificador de contenido y verificar salud, modelo, aislamiento y reversión. |

## Preparación de una versión

1. Confirmar titularidad de nombres, responsables de publicación, autenticación de mínimo privilegio y recuperación de acceso. Separar los permisos de los canales. Ningún secreto se incluye en los archivos.
2. Fijar commit, versión del cliente, API, Engine, perfiles y revisión de modelo. Mantener una matriz con versiones mínimas, combinaciones verificadas, plataformas y fin de soporte. Versionar aplicación y pesos independientemente.
3. Generar artefactos trazables, lista de dependencias y licencias, huellas de integridad y procedencia verificable. Inspeccionar archivos, ejemplos, registros y salidas de notebooks. Excluir datos restringidos y derivados privados.
4. Probar primero en un entorno de ensayo o paquete local. Ejecutar F1, F2 y casos de incompatibilidad. Probar descarga interrumpida y carga de un adaptador con la base exacta. Guardar evidencias por sistema y canal.
5. Preparar notas en español e inglés con cambios incompatibles, migración, limitaciones, instrucciones de instalación y enlaces a evidencia. Publicar solo artefactos y destinos autorizados. Verificar desde una instalación nueva antes de recomendar la versión.

## Pesos descargables

El [administrador](MODELS.md) leerá un manifiesto que fija variante, versión, origen, revisión, tamaño, formato, parámetros, precisión, licencias, procesador y dependencias. Para adaptadores, identificar base y permisos de acceso. Para pesos fusionados, verificar redistribución del conjunto completo. Vincular [ficha del modelo](../../docs/MODEL-CARD.md), [ficha de datos](../../docs/DATASET-CARD.md) y resultados por idioma, documento y equipo. Los datos y modelos restringidos permanecen fuera de todos los canales públicos.

## Incidencias

Si un canal falla, marcarlo como pendiente y mantener la última combinación compatible. Ante un defecto, retirar la recomendación del catálogo, comunicar el alcance, aplicar el mecanismo de retirada que admita el canal y emitir una versión nueva. Mantener el historial de artefactos y correcciones sin reutilizar identificadores.

## Aceptación

La entrega se considera verificada por canal cuando una persona puede instalar el artefacto, identificar versiones y reproducir el caso de control sin credenciales del equipo de desarrollo. Documentar fallos, canales aún sin verificar y ruta de retorno, incluidos clientes con caché y equipos aislados.
