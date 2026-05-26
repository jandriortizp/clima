from docx import Document
from docx.shared import Pt

from crear_guia import (
    BLUE,
    GOLD,
    GRAY,
    LIGHT_BLUE,
    NAVY,
    add_callout,
    add_table,
    code_block,
    configure_document,
    font,
    listed,
    new_heading,
    paragraph_text,
)


OUT_EXPOSICION = "Guia_paso_a_paso_para_exponer.docx"
OUT_CODIGO = "Guia_funcionamiento_y_codigo.docx"


def portada(doc, tipo, subtitulo):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    font(p.add_run("SISTEMA DE PREDICCION DIARIA DE LLUVIA EN CARTAGENA"), size=10.5, bold=True, color=GOLD)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    font(p.add_run(tipo), size=28, bold=True, color=NAVY)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(22)
    font(p.add_run(subtitulo), size=13, color=GRAY)
    add_table(
        doc,
        ["Dato", "Contenido"],
        [
            ("Equipo", "Ismael Luna Pascuales, Jandri Ortiz Pino y Jairo Valderrama"),
            ("Proyecto", "Aplicacion web integrada con un modelo J48 entrenado en Weka"),
            ("Datos", "Meteostat, estacion 80022, Cartagena, registros 2021-2026"),
            ("Resultado del sistema", "Sin lluvia, lluvia ligera o lluvia fuerte para un dia analizado"),
        ],
        [1800, 7560],
    )
    doc.add_page_break()


def crear_guia_exposicion():
    doc = Document()
    configure_document(doc)
    portada(
        doc,
        "Guia paso a paso para exponer",
        "Libreto de sustentacion basado en Prediccion_Climatica_Cartagena_Actualizada.pptx",
    )

    new_heading(doc, "1. Antes de exponer: version corregida que deben usar", 1)
    paragraph_text(doc, "La presentacion actualizada tiene 11 diapositivas y ya esta alineada con la aplicacion web y el significado real del modelo. Abran siempre Prediccion_Climatica_Cartagena_Actualizada.pptx y eviten presentar la copia original.")
    add_table(
        doc,
        ["Correccion aplicada", "Como aparece en la version actualizada", "Que deben explicar"],
        [
            ("Nombre del integrante", "Jandri Ortiz Pino en portada y cierre", "Es la escritura correcta que se debe mencionar."),
            ("Salida del modelo", "Sin lluvia / lluvia ligera / lluvia fuerte", "Son niveles diarios de lluvia porque la clase se construyo con precipitacion."),
            ("Metrica principal", "Exactitud global", "Es el porcentaje total de aciertos; precision se usa por clase."),
            ("Trabajo futuro", "Conectar la web con una API de pronostico", "La pagina web ya fue implementada; falta automatizar los datos de entrada."),
        ],
        [2100, 3400, 3860],
    )
    add_callout(
        doc,
        "Frase que deben memorizar",
        "Nuestro modelo clasifica intensidad diaria de lluvia. Conserva los nombres originales de Weka internamente, pero en la aplicacion se muestran como sin lluvia, lluvia ligera y lluvia fuerte, que es el significado correcto segun la precipitacion.",
        fill=LIGHT_BLUE,
        color=NAVY,
    )

    new_heading(doc, "2. Organizacion de la exposicion", 1)
    paragraph_text(doc, "Duracion sugerida: 10 a 12 minutos de presentacion y 3 a 5 minutos para preguntas. El reparto siguiente permite que los tres integrantes participen de manera equilibrada.")
    add_table(
        doc,
        ["Integrante", "Diapositivas / actividad", "Tiempo aproximado"],
        [
            ("Ismael", "1 a 4: presentacion, problema, objetivos y metodologia", "3:00 minutos"),
            ("Jandri", "5 a 8: dataset, limpieza, resultados y comparacion", "3:30 minutos"),
            ("Jairo", "9 y 10, demostracion web, conclusiones y diapositiva 11", "4:00 minutos"),
        ],
        [1950, 5310, 2100],
    )

    new_heading(doc, "3. Libreto diapositiva por diapositiva", 1)
    paragraph_text(doc, "No es necesario leer las diapositivas. Usen las frases siguientes como explicacion oral y pasen de una lamina a otra con naturalidad.")

    diapositivas = [
        (
            "Diapositiva 1 - Portada",
            "Ismael | 30 segundos",
            "Buenos dias. Somos Ismael Luna Pascuales, Jandri Ortiz Pino y Jairo Valderrama. Presentamos nuestro Sistema de Prediccion Diaria de Lluvia en Cartagena, desarrollado con datos locales y un modelo de aprendizaje automatico entrenado en Weka.",
            "Primero explicaremos por que este problema es relevante en nuestra ciudad.",
            "Aprendizaje automatico: tecnica mediante la cual un programa aprende patrones a partir de datos historicos.",
        ),
        (
            "Diapositiva 2 - Contexto del problema",
            "Ismael | 55 segundos",
            "Cartagena tiene calor constante, alta humedad y temporadas seca y lluviosa marcadas. Por eso tomamos registros locales de la estacion 80022 del Aeropuerto Rafael Nunez. Nuestro objetivo no es reemplazar un pronostico oficial, sino clasificar el nivel de lluvia de un dia usando condiciones meteorologicas.",
            "Con este problema definido, planteamos los objetivos del trabajo.",
            "Dataset: conjunto organizado de datos; en nuestro caso, filas diarias de variables meteorologicas.",
        ),
        (
            "Diapositiva 3 - Objetivos",
            "Ismael | 50 segundos",
            "El objetivo general fue construir un clasificador util para Cartagena. Para lograrlo recopilamos y limpiamos los datos, definimos una clase diaria, entrenamos modelos en Weka y finalmente integramos el modelo J48 en una pagina web funcional.",
            "Para ordenar el trabajo aplicamos una metodologia de mineria de datos.",
            "Clase: resultado que el modelo aprende a predecir, en este caso intensidad de lluvia.",
        ),
        (
            "Diapositiva 4 - Metodologia CRISP-DM",
            "Ismael | 60 segundos",
            "Seguimos cinco etapas: recoleccion, preprocesamiento, preparacion ARFF, entrenamiento e interpretacion. CRISP-DM nos permite mostrar que el proyecto no fue solo programar una pagina, sino preparar datos, evaluar el modelo y convertirlo en una solucion util.",
            "A continuacion mostraremos exactamente que datos se usaron y que correcciones hicimos.",
            "CRISP-DM: metodologia que organiza un proyecto de mineria de datos desde el problema hasta el uso del modelo.",
        ),
        (
            "Diapositiva 5 - Dataset y preprocesamiento",
            "Jandri | 90 segundos",
            "El conjunto final tiene 1.902 registros diarios. Usamos temperatura promedio, minima y maxima, velocidad del viento, presion, mes y epoca. Eliminamos columnas completamente vacias y creamos variables estacionales. El punto mas importante es que quitamos prcp de los predictores: la clase habia sido creada usando precipitacion, asi que mantenerla como entrada habria revelado la respuesta al modelo.",
            "Con el dataset corregido evaluamos dos algoritmos bajo las mismas condiciones.",
            "Data leakage o fuga de informacion: error en que el modelo recibe un dato que ya contiene la respuesta que debe adivinar.",
        ),
        (
            "Diapositiva 6 - Resultado J48",
            "Jandri | 55 segundos",
            "J48 obtuvo una exactitud global de 58.57 por ciento y un Kappa de 0.27. Su ventaja principal es la interpretabilidad: podemos observar las decisiones del arbol. La clase con mayor dificultad fue lluvia fuerte, porque tiene pocos registros en comparacion con las otras clases.",
            "Para comprobar si otro modelo generalizaba mejor, tambien evaluamos Naive Bayes.",
            "J48: arbol de decision de Weka. Kappa: medida del acuerdo del modelo descontando aciertos por azar.",
        ),
        (
            "Diapositiva 7 - Resultado Naive Bayes",
            "Jandri | 50 segundos",
            "Naive Bayes obtuvo 60.94 por ciento de exactitud global y Kappa de 0.3237, por encima de J48 en esta evaluacion. Esto muestra que un modelo probabilistico se ajusto mejor al conjunto disponible.",
            "La comparacion directa permite justificar que evaluamos y no seleccionamos un modelo de manera arbitraria.",
            "Naive Bayes: algoritmo que calcula la clase mas probable a partir de las variables observadas.",
        ),
        (
            "Diapositiva 8 - Comparacion",
            "Jandri | 55 segundos",
            "En las metricas de rendimiento, Naive Bayes supera a J48. Sin embargo, para la integracion web usamos J48 como modelo principal porque era el modelo planteado para el proyecto y permite explicar sus decisiones mediante un arbol. Ambos superan al clasificador base, que solo elegiria siempre la clase mayoritaria.",
            "Ahora analizaremos por que la clase de lluvia fuerte sigue siendo el reto principal.",
            "Clasificador base: referencia sencilla que siempre predice la clase mas frecuente y sirve para comparar si un modelo aporta valor.",
        ),
        (
            "Diapositiva 9 - Discusion",
            "Jairo | 60 segundos",
            "La clase sin lluvia es mas facil porque representa casi la mitad de los datos. En cambio, lluvia fuerte corresponde a pocos casos, solo 9.2 por ciento, y por eso el modelo aprende menos ejemplos de ese comportamiento. Tambien observamos que presion y temperatura promedio son variables importantes para el arbol.",
            "Estos hallazgos conducen a las conclusiones y a las mejoras propuestas.",
            "Desbalanceo de clases: situacion en la que una categoria tiene muchos menos ejemplos que las demas.",
        ),
        (
            "Diapositiva 10 - Conclusiones y futuro",
            "Jairo | 60 segundos",
            "Cumplimos la preparacion del dataset, detectamos y corregimos la fuga de informacion, evaluamos J48 y Naive Bayes, y adicionalmente ya implementamos la aplicacion web que utiliza el modelo J48 real. Como mejora futura proponemos conectar una API meteorologica, incorporar humedad y balancear la clase lluvia fuerte.",
            "Mostraremos ahora la aplicacion funcionando.",
            "API: medio que permite que un programa solicite datos a otro, por ejemplo un pronostico meteorologico.",
        ),
        (
            "Diapositiva 11 - Cierre",
            "Jairo | 20 segundos despues de la demo",
            "En conclusion, convertimos datos historicos de Cartagena en un modelo evaluado y en una aplicacion funcional. Gracias por su atencion. Quedamos atentos a sus preguntas.",
            "Abrir espacio de preguntas.",
            "Modelo entrenado: archivo que conserva lo aprendido por el algoritmo para utilizarlo sin volver a entrenar.",
        ),
    ]
    for titulo, turno, decir, transicion, termino in diapositivas:
        new_heading(doc, titulo, 2)
        add_table(
            doc,
            ["Turno", "Que decir", "Transicion", "Termino tecnico en palabras sencillas"],
            [(turno, decir, transicion, termino)],
            [1350, 4270, 1800, 1940],
        )

    new_heading(doc, "4. Demostracion de la pagina web", 1)
    paragraph_text(doc, "La demostracion debe hacerse despues de la diapositiva 10 y antes del agradecimiento final. La web demuestra que el archivo .model de Weka ya no es solamente un resultado academico, sino que fue integrado en una aplicacion.")
    new_heading(doc, "4.1 Preparacion antes de comenzar la exposicion", 2)
    for texto in [
        "Encender la aplicacion antes de ingresar al salon o antes de compartir pantalla.",
        "Abrir http://127.0.0.1:5000 y confirmar que el formulario aparece habilitado.",
        "Mantener a la mano los datos del ejemplo para no improvisar.",
        "Si van a mostrar la presentacion en pantalla completa, tener el navegador abierto en otra ventana.",
    ]:
        listed(doc, texto, numbered=True)
    new_heading(doc, "4.2 Ejemplo listo para digitar", 2)
    add_table(
        doc,
        ["Campo de la pagina", "Valor para la demostracion", "Que explicar"],
        [
            ("Fecha", "2026-06-15", "La web extrae el mes junio y calcula epoca humeda."),
            ("Temperatura minima", "25.0 °C", "Valor previsto u observado del dia."),
            ("Temperatura maxima", "32.0 °C", "Debe ser mayor que la minima."),
            ("Temperatura promedio", "28.0 °C", "Debe estar entre minima y maxima."),
            ("Velocidad del viento", "12.3 km/h", "Atributo enviado al modelo."),
            ("Presion atmosferica", "1008.2 hPa", "Variable relevante para el arbol."),
        ],
        [2600, 2360, 4400],
    )
    new_heading(doc, "4.3 Libreto durante la demostracion", 2)
    for texto in [
        "Esta es la interfaz que desarrollamos. El usuario selecciona un dia concreto e ingresa variables meteorologicas de ese dia.",
        "No pedimos el mes ni la epoca manualmente porque el sistema los calcula a partir de la fecha para evitar errores.",
        "Al pulsar el boton, el formulario envia los datos al servidor Flask sin recargar la pagina.",
        "El servidor valida los valores y envia el registro al modelo J48 guardado por Weka mediante un puente Java.",
        "En este ejemplo la salida es Lluvia ligera. Esa etiqueta corresponde a la clase interna parcialmente_nublado del modelo, traducida segun su definicion real por precipitacion.",
    ]:
        listed(doc, texto, numbered=True)
    new_heading(doc, "4.4 Demostracion de validacion", 2)
    paragraph_text(doc, "Cambien la temperatura promedio a 34 °C dejando la maxima en 32 °C y vuelvan a calcular. La pagina debe rechazar el valor porque el promedio no puede superar la maxima. Expliquen que esto evita enviar datos ilogicos al modelo.")

    new_heading(doc, "5. Preguntas probables y respuestas cortas", 1)
    add_table(
        doc,
        ["Si preguntan...", "Respondan..."],
        [
            ("¿Por que la salida se expresa como niveles de lluvia?", "La clase se construyo con precipitacion. Internamente Weka conserva sus etiquetas, pero la presentacion y la web muestran su significado correcto."),
            ("¿Por que eligieron J48 si Naive Bayes obtuvo mejor resultado?", "J48 fue el modelo principal planteado y es interpretable; Naive Bayes se reporta honestamente como mejor comparador en rendimiento."),
            ("¿Se puede saber si llovera solo escribiendo una fecha?", "No todavia. Se requieren variables meteorologicas del dia; la siguiente version las obtendra desde una API de pronostico."),
            ("¿Que mejorarian del modelo?", "Agregar humedad, aumentar registros y aplicar balanceo para representar mejor la lluvia fuerte."),
        ],
        [3700, 5660],
    )
    new_heading(doc, "6. Checklist del dia de la exposicion", 1)
    for item in [
        "Abrir Prediccion_Climatica_Cartagena_Actualizada.pptx, no la copia original.",
        "Explicar que la salida representa intensidad diaria de lluvia y no nubosidad visual.",
        "Usar el termino exactitud global cuando hablen del porcentaje total de aciertos.",
        "Practicar el cambio de expositor y la demostracion completa.",
        "Llevar capturas de respaldo del resultado por si falla la conexion o el equipo.",
        "No decir que el modelo pronostica solo con fecha; necesita mediciones del dia.",
    ]:
        listed(doc, item)
    doc.core_properties.title = "Guia paso a paso para exponer - Prediccion de lluvia en Cartagena"
    doc.save(OUT_EXPOSICION)


def crear_guia_codigo():
    doc = Document()
    configure_document(doc)
    portada(
        doc,
        "Guia para entender el funcionamiento y el codigo",
        "Explicacion sencilla del sistema, desde los datos hasta la respuesta visible en la pagina web",
    )
    new_heading(doc, "1. La idea completa en palabras sencillas", 1)
    paragraph_text(doc, "El proyecto utiliza datos historicos de clima de Cartagena para entrenar un modelo de inteligencia artificial. Ese modelo ya entrenado se conecta a una pagina web. Cuando el usuario escribe las condiciones de un dia, la pagina consulta el modelo y muestra el nivel de lluvia estimado.")
    add_callout(
        doc,
        "Presentacion alineada",
        "Esta guia corresponde a Prediccion_Climatica_Cartagena_Actualizada.pptx. En ella las clases visibles ya aparecen como sin lluvia, lluvia ligera y lluvia fuerte, y la pagina web se presenta como resultado implementado.",
        fill=LIGHT_BLUE,
        color=NAVY,
    )
    add_callout(
        doc,
        "Resumen en una sola frase",
        "La web recibe los datos de un dia, Flask los revisa, Weka ejecuta el modelo J48 y JavaScript presenta el resultado sin recargar la pantalla.",
    )
    new_heading(doc, "2. Que predice realmente el sistema", 1)
    paragraph_text(doc, "La clase original del dataset se construyo usando la cantidad de precipitacion. Por esta razon el sistema no puede asegurar si el cielo estara visualmente nublado; su salida corresponde a intensidad de lluvia.")
    add_table(
        doc,
        ["Nombre interno del modelo", "Texto que muestra la web", "Interpretacion"],
        [
            ("soleado", "Sin lluvia", "No se registra precipitacion diaria."),
            ("parcialmente_nublado", "Lluvia ligera", "Se registra precipitacion menor a 10 mm."),
            ("lluvioso", "Lluvia fuerte", "Se registra precipitacion igual o mayor a 10 mm."),
        ],
        [2700, 2800, 3860],
    )
    new_heading(doc, "3. Del dataset al modelo entrenado", 1)
    for texto in [
        "Se descargaron datos diarios reales de Meteostat para Cartagena, estacion 80022.",
        "Se eliminaron columnas sin datos utiles y se trataron valores faltantes.",
        "Se agregaron las variables mes y epoca para representar la estacionalidad local.",
        "Se creo la clase clima_dia a partir de la precipitacion.",
        "Se retiro prcp de los atributos de entrada para evitar que el modelo conociera la respuesta directamente.",
        "Se exporto el dataset final como clima_cartagena_v2.arff para abrirlo en Weka.",
        "En Weka se entreno J48 y se guardo el resultado como clima_cartagena_j48.model.",
        "El archivo .model fue conectado a la aplicacion web.",
    ]:
        listed(doc, texto, numbered=True)
    add_callout(
        doc,
        "Palabra tecnica: fuga de informacion",
        "Es cuando el modelo recibe durante el entrenamiento una variable que revela directamente la respuesta. En este proyecto ocurria si prcp estaba como entrada porque clima_dia habia sido creada a partir de prcp.",
        fill="FFF3E4",
        color="704A13",
    )

    new_heading(doc, "4. Datos que entran a la pagina", 1)
    add_table(
        doc,
        ["Campo", "Que significa", "Como se usa"],
        [
            ("Fecha", "Dia concreto que se desea analizar.", "Extrae mes y calcula epoca."),
            ("tmin", "Temperatura minima.", "Entrada del modelo."),
            ("tmax", "Temperatura maxima.", "Entrada del modelo."),
            ("tavg", "Temperatura promedio.", "Entrada del modelo."),
            ("wspd", "Velocidad del viento.", "Entrada del modelo."),
            ("pres", "Presion atmosferica.", "Entrada del modelo."),
            ("mes", "Numero de mes.", "La aplicacion lo calcula."),
            ("epoca", "Seca, transicion o humeda.", "La aplicacion la calcula."),
        ],
        [1700, 4020, 3640],
    )
    new_heading(doc, "4.1 Por que el usuario no escribe mes y epoca", 2)
    paragraph_text(doc, "Si el usuario selecciona una fecha, el sistema ya conoce el mes. A partir de ese mes tambien puede determinar la epoca que fue usada en el entrenamiento. Esto simplifica la interfaz y evita inconsistencias.")
    add_table(
        doc,
        ["Meses", "Epoca del modelo"],
        [
            ("Diciembre, enero y febrero", "seca"),
            ("Marzo, abril y noviembre", "transicion"),
            ("Mayo, junio, julio, agosto, septiembre y octubre", "humeda"),
        ],
        [5700, 3660],
    )

    new_heading(doc, "5. Arquitectura: como se comunican las partes", 1)
    code_block(
        doc,
        "USUARIO\n"
        "  | escribe fecha, temperatura, viento y presion\n"
        "  v\n"
        "FRONTEND (HTML + CSS + JavaScript)\n"
        "  | envia JSON mediante fetch\n"
        "  v\n"
        "BACKEND (Flask / Python)\n"
        "  | valida y agrega mes + epoca\n"
        "  v\n"
        "PUENTE JAVA\n"
        "  | crea la instancia compatible con ARFF\n"
        "  v\n"
        "WEKA + MODELO J48 (.model)\n"
        "  | devuelve clase y probabilidades\n"
        "  v\n"
        "PANTALLA: Sin lluvia / Lluvia ligera / Lluvia fuerte",
    )
    add_table(
        doc,
        ["Parte", "Que es", "Responsabilidad en el proyecto"],
        [
            ("Frontend", "Lo que ve y utiliza el usuario.", "Formulario, boton y panel de resultado."),
            ("Backend", "Programa que trabaja en el servidor.", "Valida los datos y coordina la prediccion."),
            ("Flask", "Libreria web de Python.", "Crea la pagina y los endpoints."),
            ("JavaScript", "Lenguaje que corre en el navegador.", "Envia el formulario y pinta la respuesta."),
            ("Java", "Lenguaje en el que funciona Weka.", "Carga y consulta el archivo .model."),
            ("Weka", "Herramienta de aprendizaje automatico.", "Ejecuta el clasificador J48 entrenado."),
        ],
        [1700, 3350, 4310],
    )

    new_heading(doc, "6. Carpeta del proyecto: archivo por archivo", 1)
    add_table(
        doc,
        ["Archivo", "Explicacion sencilla"],
        [
            ("app.py", "Es el centro del backend. Recibe solicitudes de la pagina, valida los datos y devuelve el resultado."),
            ("prediction_service.py", "Conecta Python con Java y mantiene el modelo Weka cargado para responder rapidamente."),
            ("models/clima_cartagena_j48.model", "Es el arbol J48 ya entrenado en Weka."),
            ("models/clima_cartagena_v2.arff", "Indica el orden y tipo de los atributos que espera el modelo."),
            ("java_bridge/src/WekaPredictionService.java", "Programa que lee el .model y clasifica los datos enviados por Flask."),
            ("templates/index.html", "Estructura visual del formulario y del resultado."),
            ("static/css/styles.css", "Colores, tamanos, distribucion y apariencia de la pagina."),
            ("static/js/app.js", "Envia los datos al backend y actualiza el resultado sin recargar."),
            ("tests/test_app.py", "Comprueba automaticamente validaciones y calculo de epoca."),
            ("scripts/setup_weka.ps1", "Prepara Weka y compila el puente Java."),
            ("scripts/start.ps1", "Arranca la aplicacion localmente."),
        ],
        [3550, 5810],
    )

    new_heading(doc, "7. Explicacion de app.py", 1)
    new_heading(doc, "7.1 Traduccion de las clases", 2)
    paragraph_text(doc, "El modelo fue entrenado con nombres que ya estaban en el ARFF. Para no alterar el archivo entrenado, el codigo recibe esa clase y la traduce al mensaje correcto para el usuario.")
    code_block(
        doc,
        '"soleado" -> "Sin lluvia"\n'
        '"parcialmente_nublado" -> "Lluvia ligera"\n'
        '"lluvioso" -> "Lluvia fuerte"',
    )
    new_heading(doc, "7.2 Funcion derive_epoca", 2)
    paragraph_text(doc, "Recibe el numero del mes y devuelve la temporada que el modelo conoce. Ejemplo: junio pertenece a humeda.")
    code_block(
        doc,
        "si mes es diciembre, enero o febrero -> seca\n"
        "si mes es marzo, abril o noviembre -> transicion\n"
        "en los demas meses -> humeda",
    )
    new_heading(doc, "7.3 Funcion parse_features", 2)
    paragraph_text(doc, "Convierte los datos del formulario en valores numericos, comprueba rangos y revisa que tmin sea menor o igual a tavg y que tavg sea menor o igual a tmax. Si hay un error, la prediccion no se ejecuta.")
    new_heading(doc, "7.4 Rutas o endpoints", 2)
    add_table(
        doc,
        ["Endpoint", "Metodo", "Que hace"],
        [
            ("/", "GET", "Muestra la pagina web."),
            ("/api/health", "GET", "Verifica si el modelo esta listo."),
            ("/api/predict", "POST", "Recibe datos, ejecuta el modelo y responde la prediccion."),
        ],
        [2200, 1400, 5760],
    )

    new_heading(doc, "8. Explicacion de prediction_service.py y Java", 1)
    paragraph_text(doc, "Weka fue creado en Java y el archivo .model tambien pertenece a Java. Por eso no se lee directamente desde Python. prediction_service.py abre un programa Java y le envia cada conjunto de valores.")
    for texto in [
        "Al iniciar Flask, se verifica que existan el modelo, el ARFF y weka.jar.",
        "Se abre WekaPredictionService, que carga el modelo una sola vez.",
        "El programa Java responde READY cuando ya puede predecir.",
        "Cada clic del usuario envia siete atributos: tavg, tmin, tmax, wspd, pres, mes y epoca.",
        "Java construye un registro con la estructura del ARFF y llama a classifyInstance.",
        "Weka devuelve la clase y una distribucion para las tres clases.",
        "Python transforma esa respuesta en JSON para la pagina.",
    ]:
        listed(doc, texto, numbered=True)
    add_callout(
        doc,
        "Palabra tecnica: proceso persistente",
        "Significa que Java y el modelo se mantienen abiertos mientras la pagina esta encendida. Asi no se carga el archivo .model desde cero en cada prediccion.",
    )

    new_heading(doc, "9. Explicacion del frontend", 1)
    paragraph_text(doc, "El archivo index.html crea los campos y el boton. CSS define el aspecto visual. app.js conecta el formulario con el backend.")
    new_heading(doc, "9.1 Que ocurre al pulsar el boton", 2)
    for texto in [
        "JavaScript detiene el envio tradicional del formulario para que la pagina no se recargue.",
        "Revisa campos obligatorios basicos del navegador.",
        "Convierte los datos a un objeto llamado payload.",
        "Utiliza fetch para enviar el objeto a /api/predict en formato JSON.",
        "Si el backend devuelve error, lo muestra en pantalla.",
        "Si devuelve una prediccion, presenta la etiqueta, mes, epoca y barras de probabilidad.",
    ]:
        listed(doc, texto, numbered=True)
    add_callout(
        doc,
        "Palabra tecnica: fetch y JSON",
        "fetch es la funcion de JavaScript que envia o recibe datos del servidor sin recargar la pagina. JSON es la forma de escribir esos datos con pares como fecha: 2026-06-15.",
    )

    new_heading(doc, "10. Ejemplo completo de una prediccion", 1)
    add_table(
        doc,
        ["Paso", "Dato o accion", "Resultado"],
        [
            ("1", "Fecha = 2026-06-15", "mes = 6 y epoca = humeda"),
            ("2", "tmin=25.0, tmax=32.0, tavg=28.0", "Temperaturas coherentes"),
            ("3", "wspd=12.3, pres=1008.2", "Registro completo para el modelo"),
            ("4", "Click en Calcular prediccion diaria", "Solicitud POST a /api/predict"),
            ("5", "Weka clasifica el registro", "Clase interna: parcialmente_nublado"),
            ("6", "La web traduce la clase", "Resultado visible: Lluvia ligera"),
        ],
        [950, 4200, 4210],
    )

    new_heading(doc, "11. Palabras tecnicas para estudiar", 1)
    terms = [
        ("Algoritmo", "Reglas matematicas que procesan datos para aprender o tomar una decision."),
        ("Aprendizaje automatico", "Tecnica donde un programa aprende patrones a partir de ejemplos."),
        ("ARFF", "Formato de archivo que Weka usa para leer atributos, clases y registros."),
        ("Atributo", "Dato de entrada, como temperatura o presion."),
        ("Backend", "Parte del sistema que corre en el servidor y ejecuta la logica."),
        ("Clase", "Respuesta que se quiere predecir."),
        ("Dataset", "Coleccion de registros usados para entrenar y evaluar."),
        ("Endpoint", "Direccion concreta del backend que recibe una solicitud."),
        ("Exactitud global", "Porcentaje de predicciones totales que el modelo acierta."),
        ("Flask", "Herramienta de Python para construir aplicaciones web."),
        ("Frontend", "Pantalla con la que interactua el usuario."),
        ("Fuga de informacion", "Cuando una entrada revela la respuesta y hace que el modelo parezca mejor de lo real."),
        ("Instancia", "Una fila o un dia individual del dataset."),
        ("J48", "Arbol de decision incluido en Weka."),
        ("JSON", "Formato de intercambio de datos entre la web y el servidor."),
        ("Kappa", "Metrica que compara aciertos del modelo con los que podrian ocurrir por azar."),
        ("Modelo", "Resultado guardado despues del entrenamiento."),
        ("Naive Bayes", "Modelo probabilistico usado como comparacion."),
        ("Precision", "De los casos predichos para una clase, cuantos fueron correctos."),
        ("Recall", "De los casos reales de una clase, cuantos encontro el modelo."),
        ("Validacion cruzada", "Forma de evaluar entrenando y probando en diferentes partes del dataset."),
        ("Weka", "Programa usado para entrenar y probar algoritmos de aprendizaje automatico."),
    ]
    add_table(doc, ["Termino", "Explicacion corta"], terms, [2700, 6660])

    new_heading(doc, "12. Lo que deben poder explicar sin leer", 1)
    for texto in [
        "El sistema clasifica lluvia diaria, no nubosidad real.",
        "La fecha sirve para calcular mes y epoca; no basta por si sola para predecir.",
        "Se quito prcp para evitar fuga de informacion.",
        "J48 es el modelo integrado porque permite interpretacion; Naive Bayes fue el mejor comparador en las metricas de la PPTX.",
        "Flask no lee directamente el .model; utiliza Java porque Weka funciona en Java.",
        "La mejora principal es conectar una API que obtenga las variables futuras automaticamente.",
    ]:
        listed(doc, texto)

    doc.core_properties.title = "Guia para entender el funcionamiento y el codigo - Prediccion de lluvia en Cartagena"
    doc.save(OUT_CODIGO)


if __name__ == "__main__":
    crear_guia_exposicion()
    crear_guia_codigo()
    print(OUT_EXPOSICION)
    print(OUT_CODIGO)
