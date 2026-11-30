# ADR 0002 · Reproductor YouTube y disponibilidad

**Fecha** — 2026-11-30  
**Estado** — Aceptado para el plan.

FR-005 requiere mantener el material y mostrar «Video no disponible» cuando YouTube confirme que el video no está disponible. La página necesita recibir el error del reproductor embebido. Se adopta la **API oficial IFrame Player de YouTube** con un único adaptador JavaScript local y acotado a estas tarjetas. El backend valida el identificador, almacena solo el ID y construye el reproductor con origen fijo.

Los códigos 100, 101 y 150 activan el estado de indisponibilidad para el intento actual. Los errores 2, 5 y 153, los fallos de red y los tiempos de espera agotados muestran un estado de fallo de reproducción separado, con opción de reintento. La tarjeta y los demás materiales conservan su disponibilidad. El iframe se inicia con el origen exacto y una política de referer adecuada, y se verifica CSP en el dominio real.

Se evaluaron un iframe sin API y una consulta a YouTube Data API. La API del reproductor proporciona información del intento real y cubre la restricción de inserción. La solución requiere el script oficial y una comprobación de navegador. [Referencia del reproductor](https://developers.google.com/youtube/iframe_api_reference) · [Contrato](../../specs/001-plataforma-cursos/contracts/web.md)
