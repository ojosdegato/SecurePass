# Validación gráfica en Debian 13.8 (Trixie)

El 30 de diciembre de 2026 se ejecutó SecurePass desde las fuentes con Python 3.14.4, PySide6 Essentials 6.12.1 y zxcvbn 4.5.0. El intérprete y los módulos se suministraron por separado. Los escritorios y las bibliotecas del sistema procedían del repositorio firmado de Debian estable para amd64.

**El paquete 2.0.0-1 no se puede instalar solo con los repositorios de Debian 13.** La simulación de APT encontró Python 3.13.5 y PySide6 6.8.2.1. El paquete exige Python 3.14.4 o superior en la serie 3.14, PySide6 6.10 o superior y python3-zxcvbn. El índice de stable no ofrecía python3.14 ni python3-zxcvbn. Para usar las fuentes se necesita proporcionar Python 3.14.4 y preparar el entorno del README.

## Alcance

Cada escritorio se ejecutó en un entorno Bubblewrap sin red con perfil, bus D-Bus y pantalla virtual independientes sobre Ubuntu. Se usó Xvfb a 1280 × 900 con renderizado por software. Las sesiones X11 arrancaron mediante startplasma-x11, gnome-session y xfce4-session. Se comprobó la presencia de los gestores de ventanas, el escritorio y los paneles o el shell. Los compositores Wayland se ejecutaron anidados y la aplicación usó el complemento wayland de Qt.

Se probaron la generación al abrir, los atajos Ctrl+C y Ctrl+Q, el intercambio entre procesos y la limpieza del portapapeles. La prueba no cubre el inicio de sesión con GDM o SDDM, aceleración física, todos los servicios de escritorio, la selección PRIMARY ni el resto de funciones de la interfaz. Algunos servicios auxiliares como PipeWire y los portales del escritorio emitieron avisos en el entorno aislado.

## Secuencia de comprobación

1. Configurar el temporizador a 15 segundos en un perfil desechable y abrir SecurePass. Copiar mediante Ctrl+C y leer desde otro proceso con xclip o wl-paste. Comprobar la longitud de 20 caracteres sin registrar el texto.
2. Esperar 16 segundos y consultar la selección de nuevo.
3. Volver a copiar y sustituir la selección con un texto de prueba mediante xclip o wl-copy. Cerrar mediante Ctrl+Q y comparar el contenido externo.
4. Volver a abrir, copiar otro resultado y cerrar antes del vencimiento. Consultar la selección un segundo después y compararla con el texto anterior.

## Resultados

| Entorno | Protocolo | Copia | Tras 15 s | Texto externo al salir | Cierre antes de 15 s |
| --- | --- | --- | --- | --- | --- |
| Plasma 6.3.6 con KWin | X11 | 20 caracteres | Vacío | Conservado | Vacío |
| GNOME Shell 48.7 con Mutter | X11 | 20 caracteres | Vacío | Conservado | Vacío |
| XFCE 4.20 con Xfwm y Clipman 1.6.6 | X11 | 20 caracteres | Vacío | Conservado | Vacío |
| Plasma 6.3.6 con KWin Wayland | Wayland | 20 caracteres | Vacío | Conservado | Vacío |
| GNOME Shell 48.7 anidado | Wayland | 20 caracteres | Vacío | Conservado | Vacío |
| Weston 14.0.2 | Wayland | 20 caracteres | Vacío | Conservado | Vacío |

Antes de corregir la aplicación, al cerrar se recuperó la misma contraseña en GNOME y Plasma sobre X11 y en Weston. En Weston también seguía disponible al vencer el temporizador. SecurePass ahora reemplaza la selección propia con texto vacío y, si la sustitución se realiza al cerrar, mantiene el bucle de eventos de Qt activo 300 ms para atender las peticiones del escritorio. Además, incluye la marca de contenido sensible que reconoce Klipper.

Estos resultados se refieren al contenido que se puede pegar en ese momento. Un gestor externo puede conservar su propio historial. No se garantiza el borrado en otros procesos ni en sus archivos.
