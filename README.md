# StormFlow · Ciudad Bicentenario

Simulación académica de lluvia, tránsito y acumulación en la red de Cartagena. Aplicación de escritorio para Python 3.11 o posterior con Tkinter. Incluye el plano del anexo, los datos, el informe técnico y capturas de la aplicación.

## Abrir en Windows

Extrae toda la carpeta del ZIP y abre **Iniciar_Windows.bat**. El primer inicio descarga las dependencias en un entorno virtual de la carpeta y requiere conexión. Las siguientes ejecuciones utilizan los datos y el plano locales. El instalador de Python debe incluir Tcl/Tk.

En otros sistemas con Python y Tkinter, desde esta carpeta:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Probar el agua con un clic

1. La aplicación abre una ejecución de lluvia moderada, pausada en el minuto 12. La tubería P12 aparece seleccionada. Arrastra la vista 3D para girarla o pulsa **Ampliar vista 3D**. El agua se anima si hay volumen en tránsito. La profundidad es ilustrativa. Haz clic en el pozo 8 o escribe 8 en el buscador. La ficha muestra caudal entrante, caudal saliente y volumen retenido. La animación ilustra el flujo de ese instante, incluso mientras examinas un fotograma en pausa.
2. Selecciona el pozo 9 para ver una fuente con acumulación. Cambia el minuto con el deslizador. Los valores provienen de la simulación y los eventos de la ficha solo llegan hasta el instante consultado.
3. Elige Reproducir para avanzar o Paso para inspeccionar el intervalo siguiente. Arrastra el mapa para desplazarlo y usa la rueda o los botones para ampliar. Selecciona el tramo entre dos pozos para consultar la tubería.
4. Abre **Configurar lluvia**. Para cambiar la configuración, selecciona escenario, duración de lluvia, duración total y paso. Pulsa Iniciar escenario. El selector de color alterna entre la demanda (incluye el volumen pendiente) y el porcentaje de capacidad efectivamente utilizado. Las partículas indican agua en tránsito.
5. En Resultados compara las cinco lluvias a igual horizonte. El CSV incluye cada intervalo, el balance, las tuberías y las consultas registradas. La comparación y el informe consideran toda la ejecución calculada, independientemente de dónde esté el deslizador.

## Organización y pruebas

- **carga**, **datos** y **datos_originales** organizan la lectura, los CSV normalizados y el libro original.
- **modelo**, **estructuras** y **algoritmos** representan pozos, tuberías, recorridos e índices.
- **simulacion** contiene las reglas hidráulicas, los estados y el motor independiente de la interfaz.
- **gui**, **recursos** y **reportes** contienen el mapa, las vistas, sus coordenadas aproximadas y la exportación.
- **pruebas** cubre la red, las estructuras, el balance y la interacción con Tk.
- **docs** contiene el informe, la guía de demostración, capturas y una animación grabada de la aplicación.

```bash
python -m unittest discover -v
python -m carga.convertir_excel datos_originales/DataSetBicentenario.xlsx datos
```

La prueba del clic necesita una pantalla. Los cálculos y demás pruebas funcionan sin interfaz gráfica. El PDF documenta las hipótesis académicas para contrastarlas con las indicaciones definitivas del docente.
