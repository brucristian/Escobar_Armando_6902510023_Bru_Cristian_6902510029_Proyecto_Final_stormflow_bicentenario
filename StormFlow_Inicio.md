# Cómo ejecutar StormFlow en Windows, macOS y Linux

Esta guía corresponde a la aplicación de escritorio incluida en `StormFlow_Pozos_3D.zip`. El archivo que abre la ventana es `main.py`. Si solo quieres practicar con la simulación de estructuras, abre `StormFlow_Interactivo.html` con doble clic. Para ese ejercicio basta con el navegador.

## Antes de empezar

1. Extrae el ZIP completo. Dentro encontrarás una carpeta llamada `Escritorio`.
2. Abre **esa carpeta del proyecto** en Visual Studio Code y selecciona **Terminal → Nueva terminal**. También puedes abrir una terminal del sistema en la misma carpeta. Debes ver juntos `main.py`, `requirements.txt`, `datos/` y `recursos/`.
3. Usa Python **3.11 o 3.12 de 64 bits**, las versiones recomendadas por el proyecto. Los comandos siguientes usan 3.12. Si tienes 3.11, sustituye `-3.12` por `-3.11` en Windows o `python3.12` por `python3.11` en macOS y Linux.

La primera instalación necesita internet para descargar las dependencias. Los comandos crean un entorno llamado `.venv` en la carpeta del proyecto y llaman directamente a su intérprete. Puedes copiarlos sin activar el entorno.

## Windows · PowerShell

Si necesitas instalar Python, usa el instalador de Python 3.12 de [python.org](https://www.python.org/downloads/windows/) con el lanzador `py` habilitado.

**Primera ejecución** desde la carpeta del proyecto

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Si PowerShell dice que no reconoce `py`, prueba `python --version`. Si muestra 3.11 o 3.12, crea el entorno con `python -m venv .venv` y continúa con las dos últimas líneas.

**Las próximas veces** solo ejecuta

```powershell
.\.venv\Scripts\python.exe main.py
```

## macOS · Terminal

Si necesitas instalar Python, puedes usar el instalador de Python 3.12 para macOS de [python.org](https://www.python.org/downloads/macos/). Después abre una terminal nueva en la carpeta del proyecto.

**Primera ejecución**

```bash
python3.12 --version
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python main.py
```

Si tu instalación usa el nombre `python3`, comprueba `python3 --version`. Si muestra 3.11 o 3.12, puedes crear el entorno con `python3 -m venv .venv`.

**Las próximas veces** solo ejecuta

```bash
./.venv/bin/python main.py
```

## Linux · Terminal

Abre la terminal desde una sesión con escritorio gráfico. Comprueba qué versión ofrece tu distribución con `python3 --version`. Si es 3.11 o 3.12, ejecuta lo siguiente desde la carpeta del proyecto.

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python main.py
```

Si el comando predeterminado apunta a otra versión, instala Python 3.11 o 3.12 con el gestor de tu distribución y crea el entorno con el nombre específico, por ejemplo `python3.12 -m venv .venv`. En Debian o Ubuntu, si aparece un error sobre `ensurepip`, instala el paquete de entornos correspondiente a tu versión, por ejemplo `sudo apt install python3.12-venv` para Python 3.12, y repite la creación del entorno.

**Las próximas veces** solo ejecuta

```bash
./.venv/bin/python main.py
```

## Cómo comprobar que abrió correctamente

La ventana inicial muestra la tubería **P12** en lluvia moderada. Para reproducir un ejemplo del proyecto, busca el pozo **11** y mueve el reloj al **minuto 23**. Con la configuración inicial, la entrada y la salida deben mostrar aproximadamente **68,59 L/s** cada una y la reserva **0,00 m³**.

## Ejecutar con F5 en Visual Studio Code

Instala las extensiones **Python** y **Python Debugger** de Microsoft. Con la carpeta del proyecto abierta, pulsa `Ctrl + Shift + P` en Windows o Linux, o `Cmd + Shift + P` en macOS. Busca **Python: Select Interpreter** y elige el Python de `.venv` que creaste arriba. Pulsa **F5** y selecciona **StormFlow** si aparece una lista de configuraciones.

## Si algo falla

| Mensaje o síntoma | Qué hacer |
|---|---|
| No encuentra `main.py` o `requirements.txt` | Escribe `dir` en PowerShell o `ls` en macOS y Linux. Abre la carpeta extraída que contiene ambos archivos. |
| Aparece `No module named PySide6` o `moderngl` | Ejecuta de nuevo la línea de instalación de tu sistema. Después abre la aplicación con el mismo Python de `.venv`. |
| Windows muestra un aviso amarillo sobre scripts fuera de `PATH` | Espera a que termine la instalación. Si terminó correctamente, ejecuta la línea que abre `main.py` con el Python de `.venv`. |
| El mapa abre y la pieza dice «Vista simplificada» | Revisa el mensaje de la terminal. El renderizador 3D requiere ModernGL y un contexto OpenGL 3.3. Comprueba la instalación y el controlador gráfico del equipo. |
| Se abre una consola que pide presionar una tecla | Abre una terminal en la carpeta del proyecto y ejecuta el comando de inicio de tu sistema. Así podrás leer cualquier mensaje que aparezca. |
