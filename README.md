# Sistema de Prediccion Diaria de Lluvia en Cartagena

Aplicacion web para clasificar la intensidad de lluvia de un dia en Cartagena de
Indias usando el modelo J48 entrenado en Weka con datos de Meteostat, estacion
80022, periodo 2021-2026.

## Alcance del modelo

El modelo analiza un registro diario. La fecha elegida se utiliza para calcular
`mes` y `epoca`; no permite pronosticar solo a partir de la fecha. Para evaluar
un dia futuro deben ingresarse variables meteorologicas previstas para ese dia.

Las clases guardadas en el modelo se presentan con el significado que realmente
proviene de la variable de precipitacion del dataset:

| Clase interna Weka | Salida visible | Definicion original |
| --- | --- | --- |
| `soleado` | Sin lluvia | `prcp = 0 mm` |
| `parcialmente_nublado` | Lluvia ligera | `0 < prcp < 10 mm` |
| `lluvioso` | Lluvia fuerte | `prcp >= 10 mm` |

## Estructura

```text
sistema_prediccion_lluvia_cartagena/
|-- app.py                         Aplicacion Flask y endpoint REST
|-- prediction_service.py          Proceso persistente para Weka
|-- models/
|   |-- clima_cartagena_j48.model  Modelo J48 serializado
|   `-- clima_cartagena_v2.arff    Estructura exacta de atributos
|-- java_bridge/
|   |-- src/WekaPredictionService.java
|   `-- bin/                       Clase compilada por setup_weka.ps1
|-- static/css/styles.css
|-- static/js/app.js
|-- templates/index.html
|-- scripts/setup_weka.ps1
|-- scripts/start.ps1
`-- tests/test_app.py
```

## Requisitos

- Python 3.10 o superior.
- Java JDK 17 para preparar la integracion por primera vez. Al ejecutar la
  aplicacion basta Java Runtime 17 o el JDK.
- Conexion a internet durante la preparacion, para descargar `weka.jar`.

Weka es Java: el archivo `.model` no se interpreta con Python directamente. El
backend inicia un proceso Java, carga el modelo una sola vez y mantiene ese
proceso listo para responder las solicitudes de Flask.

## Instalacion en Windows

Desde PowerShell, dentro de esta carpeta:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File .\scripts\setup_weka.ps1
.\.venv\Scripts\python.exe app.py
```

Abra en el navegador:

```text
http://127.0.0.1:5000
```

Si `java.exe` no esta en `PATH`, puede indicar su ubicacion antes de iniciar:

```powershell
$env:JAVA_EXE = "C:\ruta\al\jdk-17\bin\java.exe"
.\.venv\Scripts\python.exe app.py
```

El script abreviado
`powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1` crea el entorno
virtual si falta, instala Flask y arranca el servidor; previamente debe haberse
ejecutado `setup_weka.ps1`. Este parametro permite ejecutar solamente el script
local solicitado cuando PowerShell bloquea archivos `.ps1`.

## Uso

1. Seleccione la fecha del dia que desea analizar.
2. Ingrese temperatura minima, maxima y promedio, velocidad del viento y
   presion atmosferica del mismo dia.
3. Pulse **Calcular prediccion diaria**.
4. La interfaz mostrara la clase traducida, mes/temporada usados y la
   distribucion de probabilidades entregada por J48.

Ejemplo de llamada al endpoint:

```http
POST /api/predict
Content-Type: application/json

{
  "fecha": "2026-06-15",
  "tavg": 28.0,
  "tmin": 25.0,
  "tmax": 32.0,
  "wspd": 12.3,
  "pres": 1008.2
}
```

## Pruebas

Las pruebas de validacion y contrato HTTP no requieren Java:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

La comprobacion final con el modelo real se realiza al arrancar la aplicacion:
el boton se habilita unicamente cuando Weka cargo correctamente el `.model`.

## Mejora recomendada

En una segunda version, el formulario puede consultar una API de pronostico
meteorologico para Cartagena a partir de la fecha seleccionada. Asi se llenan
temperatura, viento y presion automaticamente y se conserva el mismo endpoint
de prediccion.

## Fuentes tecnicas

- Datos del proyecto: [Meteostat, estacion 80022](https://meteostat.net/es/station/80022)
- Weka: [documentacion oficial de descarga](https://waikato.github.io/weka-wiki/downloading_weka/)
- Dependencia Weka usada: [weka-stable 3.8.6 en Maven Central](https://repo1.maven.org/maven2/nz/ac/waikato/cms/weka/weka-stable/3.8.6/)
