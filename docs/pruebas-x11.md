# Portapapeles en Debian Sid

Prueba de integración del 30 de diciembre de 2026. Se ejecutó el lanzador del paquete 2.0.0-1 extraído junto con las dependencias de Debian Sid en un sistema de archivos temporal. El anfitrión era Ubuntu 26.04. Cada sesión usó Bubblewrap sin red, un perfil independiente, D-Bus, Xvfb y Openbox. Qt utilizó el complemento xcb con Python 3.14.11 y PySide6 6.11.2. Parcellite se inició sin icono de bandeja.

## Procedimiento

1. Abrir una sesión desechable y configurar el temporizador de SecurePass en 15 segundos.
2. Enviar Ctrl+C con xdotool a la ventana activa. Leer la selección CLIPBOARD con xclip desde otro proceso. Comprobar la longitud inicial de 20 caracteres y volver a leer tras 16 segundos.
3. Revisar la primera entrada y el número de filas con CopyQ o buscar el dato ficticio en el historial del perfil de Parcellite.
4. Copiar de nuevo, sustituir el contenido desde xclip, cerrar con Ctrl+Q y comprobar que el texto externo permanece.
5. Abrir de nuevo, copiar otro resultado y cerrar antes del vencimiento. Comparar el texto posterior con el resultado copiado.

Se usaron exclusivamente valores sintéticos. No se registraron los secretos en el informe. La prueba cubre la selección CLIPBOARD de X11. No cubre PRIMARY, Wayland, una instalación completa con dpkg ni una sesión física de Debian estable.

## Resultados

| Gestor | Tras 15 s | Al cerrar antes de 15 s | Historial |
| --- | --- | --- | --- |
| Ninguno | Vacío | Vacío | Sin gestor |
| CopyQ 17.0.0 | Vacío | Vacío | Cero filas tras el temporizador |
| Parcellite 1.2.1 | Vacío | Restauró el mismo secreto | Conservó el secreto |

En los tres casos se conservó el texto de otra aplicación al salir. Antes de marcar las copias como sensibles, CopyQ guardaba el resultado. Antes de reemplazar el contenido con texto vacío, Parcellite restauraba un texto de 20 caracteres también al expirar el temporizador.

**Con Parcellite, evita copiar secretos mientras esté activa la captura o restauración del historial.** El temporizador no elimina los datos que haya guardado otra aplicación.
