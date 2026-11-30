# ADR 0001 · Arquitectura web de la v1

**Fecha** — 2026-11-30  
**Estado** — Aceptado para el plan.

La plataforma requiere acceso privado a materiales y entregas, ejecución en un servidor con disco local y desarrollo en Windows. La base será Django 5.2 LTS con MySQL 8.4, apps por dominio y plantillas Django. Las vistas delegan en servicios y políticas reutilizables. Las restricciones de integridad se comprueban con MySQL y las transacciones pertenecen a los servicios.

El transporte privado parte de Django Storage y vistas autorizadas que responden a rangos simples. El uso de un mecanismo nativo del host depende de demostrar el mismo contrato. Tailwind 4 se compila con el binario fijado para Windows y el CSS minificado se incluye en la entrega. Los avisos internos se confirman en la misma transacción que las calificaciones y sus eventos auditables.

Se evaluaron un empaquetador npm, un servidor de archivos público y procesamiento con un intermediario de mensajes. La decisión permite usar el mismo código en hosting compartido apto o en un servidor propio. La validación en el host verifica rangos, subida y capacidad antes de publicar. [Investigación y fuentes](../../specs/001-plataforma-cursos/research.md)
