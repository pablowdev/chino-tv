# Descargador de YouTube HD + Subtítulos

Aplicación sencilla de escritorio para Windows que usa `yt-dlp` y `ffmpeg` para descargar videos de YouTube en HD (MP4) junto con sus subtítulos en archivos `.srt` separados.

## Cómo usar
1. Haz doble clic en **`Descargar-YouTube.bat`** para usar la ventana de escritorio, o abrí **`Chino-TV.bat`** en la raíz del proyecto para prender todo junto.
2. Pega el enlace del video de YouTube.
3. Por defecto se guarda en `Videos\Chino TV` de tu usuario, pero puedes elegir cualquier otra carpeta con **Cambiar carpeta...**.
4. Los subtítulos en **Español**, **Inglés** y **Chino simplificado** vienen marcados por defecto (incluyendo subtítulos automáticos si no hay oficiales).
5. Si YouTube solicita confirmar inicio de sesión en tu conexión, puedes elegir tu navegador o un archivo `cookies.txt` en **Sesión YouTube (opcional)**.
6. Haz clic en **Descargar video**.

## Servicio local para Zimu Subtitler Web (PC y celular)
1. Haz doble clic en **`Iniciar-Servidor-Movil.bat`** (escucha solo en `127.0.0.1:8766`, sin quedar expuesto a la red Wi-Fi ni chocar con el puerto 8765 de AnkiConnect).
2. Zimu Subtitler Web (`/app/`) se conecta automáticamente a este servicio local para bajar videos en HD cuando pegás un enlace desde tu PC o celular.

## Archivos
- `Descargar-YouTube.bat`: Lanzador de escritorio en la PC (sin consola negra).
- `Iniciar-Servidor-Movil.bat`: Inicia el servidor web local para controlar las descargas desde tu Android.
- `descargador_youtube.py`: Interfaz gráfica de escritorio y lógica compartida de `yt-dlp`.
- `servidor_movil.py`: Servidor web y app móvil para Android.
- `subtitulos_helper.py`: Convierte chino tradicional a simplificado (`zhconv`) y traduce en la PC los subtítulos `.srt` que falten con los modelos locales de Argos.
