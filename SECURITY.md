# Seguridad

SecurePass trabaja localmente sin cuentas ni telemetría. No escribe los resultados en preferencias o registros. Al cerrar se vacían los campos y las tablas. Python y Qt pueden conservar copias en memoria, en el sistema de intercambio o en volcados. No se garantiza su borrado físico.

El temporizador predeterminado es de 30 segundos. Admite 15, 30, 60 o desactivación. Al vencer o cerrar se intenta borrar la copia si sigue coincidiendo. La selección primaria de X11, otras aplicaciones y los gestores de historial pueden conservar copias. Evita copiar secretos en equipos compartidos.

En X11 y Wayland, SecurePass sustituye el texto por una cadena vacía si la copia sigue siendo suya. Si la sustituye al cerrar, mantiene Qt activo 300 ms para que el escritorio pueda procesar el cambio. Un cierre forzado puede interrumpir este proceso. Solicita a los gestores compatibles que excluyan el contenido del historial. Cada gestor decide si respeta esas marcas. Parcellite 1.2.1 puede conservar la contraseña y volver a exponerla al salir de SecurePass. Si utilizas un gestor que restaura copias, evita copiar secretos o desactiva la captura y la restauración antes de hacerlo.

Cada exportación exige confirmación y crea un archivo nuevo con permisos máximos 0600. No usa archivos temporales. Si falla la escritura, revisa si quedó un archivo parcial. Evita carpetas sincronizadas y sistemas de archivos sin permisos Unix.

Comunica posibles vulnerabilidades en privado al mantenedor indicado en packaging/debian/control. Incluye versión, plataforma, impacto y pasos con datos ficticios. Evita enviar contraseñas reales o volcados de memoria.
