# SecurePass 2.0.0

Aplicación de escritorio en español e inglés para generar contraseñas, frases y PIN sin conexión. Usa Python, Qt 6 mediante PySide6 y el módulo estándar `secrets`. Autor Javier Cachón Garrido. [Licencia GNU GPLv3](LICENSE).

| Tema claro | Tema oscuro |
| --- | --- |
| ![Generador claro](docs/Claro.png) | ![Generador oscuro](docs/Oscuro.png) |

Capturas de la ventana Qt con el resultado oculto, obtenidas en modo sin pantalla.

## Instalación y ejecución

Se ha probado con Python 3.14.4 en Ubuntu 26.04. El paquete requiere Python 3.14.4, PySide6 6.10 o posterior y python3-zxcvbn 4.5 o posterior en los repositorios del sistema. Comprueba las dependencias de tu distribución antes de instalar. También se ha probado el portapapeles en [Debian Sid con X11 y Openbox](docs/pruebas-x11.md). Las pruebas desde fuentes en [Debian 13.8 con Plasma, GNOME, XFCE y Wayland](docs/debian-estable.md) utilizaron sesiones virtuales aisladas.

**Debian 13 estable** carece de algunas dependencias del paquete 2.0.0-1. En esa distribución usa las instrucciones desde las fuentes con Python 3.14.4 instalado por separado.

Desde el directorio de descarga, después de verificar la versión firmada cuando esté disponible, ejecuta

```bash
apt-get -s install ./securepass_2.0.0-1_all.deb
sudo apt install ./securepass_2.0.0-1_all.deb
securepass
```

También puedes abrir SecurePass desde Utilidades. Para ejecutar desde las fuentes con Python 3.14.4 y venv, desde la raíz del proyecto usa

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m securepass
```

El lanzador anterior `python securepass.py` sigue disponible en el entorno.

## Uso y configuración

- **Contraseña** permite entre 4 y 256 caracteres, con 20 por defecto. Añade caracteres para formar una categoría adicional. Las exclusiones tienen prioridad. Puedes exigir todas las categorías, excluir ambiguos, impedir repeticiones consecutivas y evitar secuencias de tres caracteres.
- **Frase** elige de 3 a 12 palabras con reemplazo entre 246 entradas locales. Las diez predeterminadas aportan unos 79,4 bits. Usa un separador sin letras, por ejemplo un espacio. La inicial mayúscula es determinista. Puedes añadir un dígito y un símbolo aleatorios al final.
- **PIN** genera de 4 a 32 dígitos, incluidos ceros iniciales.
- Pulsa **Generar** después de cambiar opciones. Al cambiar entre contraseña, frase y PIN se vacía el resultado anterior. Al minimizar o cambiar de pestaña principal se ocultan los secretos visibles. Para lotes de hasta 1.000 elementos, selecciona una fila para copiarla. Durante la generación puedes consultar el progreso o pulsar **Cancelar** para descartar todo el lote. Exportar guarda el lote completo en un TXT nuevo.
- **Analizar** comprueba patrones y diccionarios locales en entradas de hasta 256 caracteres Unicode. zxcvbn puntúa hasta 72 caracteres. Para entradas más largas se muestran los indicadores locales. La estimación es orientativa.
- **Ajustes → Idioma** permite elegir Español o English. Pulsa **Aplicar** para cambiar la interfaz sin reiniciar. La elección se conserva al volver a abrir la aplicación. El vocabulario de las frases sigue en español. En Ajustes también puedes cambiar el tema y el temporizador para la siguiente copia. El modo automático sigue el esquema que comunica Qt. QSettings recuerda la longitud y las categorías básicas tras generar correctamente una contraseña con alguna de esas categorías. El historial, opcional, conserva hasta 100 resultados durante la sesión.
- Ctrl+G y Ctrl+R generan, Ctrl+C copia, Ctrl+, abre ajustes, F1 muestra ayuda y Ctrl+Q cierra. Los campos editables conservan sus propios atajos.

**Ayuda** (F1) muestra los atajos y los datos del autor, Javier Cachón Garrido · [javiercachon.com](https://javiercachon.com) · [contacto@javiercachon.es](mailto:contacto@javiercachon.es).

## Seguridad y verificación

**Aviso para usuarios de Parcellite**. En X11, Parcellite 1.2.1 restauró la contraseña al cerrar SecurePass. Evita copiar secretos mientras el gestor capture o restaure el historial.

Lee [las limitaciones](SECURITY.md) antes de exportar. Los TXT quedan sin cifrar. La barra alcanza su máximo en 128 bits. Con el filtro de secuencias se indica un límite superior cuando el recuento no es exacto. Consulta el [cálculo](docs/arquitectura.md).

El paquete local de desarrollo se entrega sin firma. Para una publicación firmada, importa la clave pública del autor y contrasta su huella por un canal independiente. Descarga ambos archivos, las sumas y las dos firmas en la misma carpeta. Comprueba la huella del firmante y el éxito de cada comando.

```bash
gpg --verify SHA256SUMS.asc SHA256SUMS
sha256sum -c SHA256SUMS
gpg --verify securepass_2.0.0-1_all.deb.asc securepass_2.0.0-1_all.deb
```

Las sumas por sí solas no autentican al autor. Una firma válida tampoco equivale a una auditoría de seguridad.

## Desarrollo y distribución

Con el entorno de desarrollo activo, ejecuta

```bash
QT_QPA_PLATFORM=offscreen python -m pytest -q
ruff check securepass securepass.py tests
ruff format --check securepass securepass.py tests
mypy --ignore-missing-imports securepass
bash packaging/build.sh
```

La construcción requiere Bash, GNU tar, gzip, dpkg-deb y Lintian. Genera en `dist/` el paquete independiente de arquitectura, las fuentes y SHA256SUMS. Las bibliotecas nativas se instalan como dependencias. Solo el responsable autorizado debe ejecutar `bash packaging/sign.sh HUELLA_COMPLETA` con su clave existente.

[Historial de versiones](CHANGELOG.md) · [Contribuciones](CONTRIBUTING.md) · [Notas para v2.0.0](docs/publicacion.md)
