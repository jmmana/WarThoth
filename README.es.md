# WarThoth

<p align="center"><strong>Inteligencia documental open source para automatización empresarial.</strong></p>

WarThoth, creado por WarlockCode, convierte facturas, órdenes de compra, recibos y documentos empresariales en JSON validado, versionado y con evidencia de origen.

## Qué incluye

- WarThoth Engine para ingestión, OCR, extracción y validación.
- API REST para ERPs, RPA y aplicaciones.
- App para revisión humana.
- Múltiples perfiles JSON por tipo de documento.
- Separación entre cabecera, detalle, impuestos por línea e impuestos globales.
- Perfiles orientados a DIAN y SAT.
- Entrenamiento reproducible de LayoutLMv3 en Kaggle.
- Arquitectura local-first para proteger documentos financieros.

## Documentos

La primera versión contempla facturas, órdenes de compra, recibos, notas crédito, notas débito, remisiones y cotizaciones.

## Perfiles JSON

Un mismo documento puede producir JSON canónico, JSON de factura, compras, contabilidad, impuestos, DIAN/SAT y evidencia sin procesarlo nuevamente.

## Estado

WarThoth está en fase de planificación y arquitectura. Este repositorio define primero el producto, los contratos, el modelo, la gobernanza de datos y las épicas de implementación.

Consulta el [README principal en inglés](README.md), el [modelo documental](docs/DOCUMENT-MODEL.md), los [perfiles JSON](docs/DOCUMENT-PROFILES.md) y las [épicas](https://github.com/jmmana/WarThoth/issues).