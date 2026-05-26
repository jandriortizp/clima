from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "Guia_documentacion_codigo_y_exposicion.docx"

NAVY = "10384C"
BLUE = "146C78"
LIGHT_BLUE = "E8F1F2"
PALE = "F4F7F7"
GOLD = "B98026"
GRAY = "566B73"
WHITE = "FFFFFF"
RED = "9B3429"


def font(run, size=None, bold=None, color=None, name="Calibri", italic=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)


def paragraph_text(doc, text="", style=None, bold_lead=None):
    p = doc.add_paragraph(style=style)
    if bold_lead and text.startswith(bold_lead):
        first = p.add_run(bold_lead)
        font(first, bold=True)
        remainder = p.add_run(text[len(bold_lead):])
        font(remainder)
    else:
        r = p.add_run(text)
        font(r)
    return p


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=100, start=120, bottom=100, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        element = margins.find(qn(f"w:{side}"))
        if element is None:
            element = OxmlElement(f"w:{side}")
            margins.append(element)
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths):
    table.autofit = False
    table.allow_autofit = False
    total = sum(widths)
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(total))
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:type"), "dxa")
    tbl_ind.set(qn("w:w"), "120")
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        grid.append(grid_col)
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = Inches(width / 1440)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tc_w = cell._tc.get_or_add_tcPr().find(qn("w:tcW"))
            tc_w.set(qn("w:type"), "dxa")
            tc_w.set(qn("w:w"), str(width))
            set_cell_margins(cell)


def style_cell_text(cell, color=None, bold=False, size=10):
    for p in cell.paragraphs:
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        for r in p.runs:
            font(r, size=size, bold=bold, color=color)


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    header_properties = table.rows[0]._tr.get_or_add_trPr()
    repeat_header = OxmlElement("w:tblHeader")
    repeat_header.set(qn("w:val"), "true")
    header_properties.append(repeat_header)
    header = table.rows[0].cells
    for cell, value in zip(header, headers):
        cell.text = value
        shade(cell, NAVY)
        style_cell_text(cell, WHITE, True, 9.5)
    for values in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, values):
            cell.text = value
            style_cell_text(cell, None, False, 9.5)
        if len(table.rows) % 2 == 1:
            for cell in cells:
                shade(cell, PALE)
    set_table_geometry(table, widths)
    after = doc.add_paragraph()
    after.paragraph_format.space_after = Pt(2)
    return table


def add_callout(doc, heading, text, fill=LIGHT_BLUE, color=NAVY):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    shade(cell, fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(heading)
    font(r, size=11, bold=True, color=color)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = 1.15
    font(p2.add_run(text), size=10.5, color=color)
    set_table_geometry(table, [9360])
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)


def new_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    font(p.add_run(text), bold=True)
    return p


def number_definitions(doc):
    numbering = doc.part.numbering_part._element

    def create_num(abstract_id, num_id, fmt, text, left, hanging):
        abstract = OxmlElement("w:abstractNum")
        abstract.set(qn("w:abstractNumId"), str(abstract_id))
        level = OxmlElement("w:lvl")
        level.set(qn("w:ilvl"), "0")
        start = OxmlElement("w:start")
        start.set(qn("w:val"), "1")
        level.append(start)
        num_fmt = OxmlElement("w:numFmt")
        num_fmt.set(qn("w:val"), fmt)
        level.append(num_fmt)
        lvl_text = OxmlElement("w:lvlText")
        lvl_text.set(qn("w:val"), text)
        level.append(lvl_text)
        ppr = OxmlElement("w:pPr")
        ind = OxmlElement("w:ind")
        ind.set(qn("w:left"), str(left))
        ind.set(qn("w:hanging"), str(hanging))
        ppr.append(ind)
        level.append(ppr)
        abstract.append(level)
        numbering.append(abstract)
        num = OxmlElement("w:num")
        num.set(qn("w:numId"), str(num_id))
        ref = OxmlElement("w:abstractNumId")
        ref.set(qn("w:val"), str(abstract_id))
        num.append(ref)
        numbering.append(num)

    create_num(70, 70, "decimal", "%1.", 540, 270)
    create_num(71, 71, "bullet", "•", 540, 270)


def listed(doc, text, numbered=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    num_pr = OxmlElement("w:numPr")
    ilvl = OxmlElement("w:ilvl")
    ilvl.set(qn("w:val"), "0")
    num_id = OxmlElement("w:numId")
    num_id.set(qn("w:val"), "70" if numbered else "71")
    num_pr.append(ilvl)
    num_pr.append(num_id)
    p._p.get_or_add_pPr().append(num_pr)
    font(p.add_run(text), size=11)
    return p


def code_block(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    shade(cell, "F2F4F5")
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    for index, line in enumerate(text.splitlines()):
        if index:
            p.add_run().add_break()
        font(p.add_run(line), size=9, name="Consolas", color="25333A")
    set_table_geometry(table, [9360])
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def configure_document(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25
    for style_name, size, before, after, color in (
        ("Heading 1", 16, 18, 10, BLUE),
        ("Heading 2", 13, 14, 7, BLUE),
        ("Heading 3", 12, 10, 5, NAVY),
    ):
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    font(header.add_run("Guía técnica y de sustentación | Predicción de lluvia en Cartagena"), size=9, color=GRAY)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    font(footer.add_run("Ismael Luna Pascuales · Jandri Ortiz Pino · Jairo Valderrama  |  "), size=9, color=GRAY)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)
    number_definitions(doc)


def cover(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    font(p.add_run("GUÍA TÉCNICA Y DE SUSTENTACIÓN"), size=11, bold=True, color=GOLD)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    font(p.add_run("Sistema de Predicción Diaria de Lluvia en Cartagena"), size=29, bold=True, color=NAVY)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(26)
    font(
        p.add_run("Integración de un modelo J48 entrenado en Weka con una aplicación web Flask"),
        size=14,
        color=GRAY,
    )
    add_table(
        doc,
        ["Elemento", "Información"],
        [
            ("Equipo", "Ismael Luna Pascuales, Jandri Ortiz Pino y Jairo Valderrama"),
            ("Fuente de datos", "Meteostat, estación 80022 - Aeropuerto Rafael Núñez, Cartagena"),
            ("Período", "2021 a 2026"),
            ("Modelo principal", "Árbol de decisión J48, entrenado y exportado desde Weka"),
            ("Producto", "Página web que clasifica intensidad diaria de lluvia"),
        ],
        [2250, 7110],
    )
    add_callout(
        doc,
        "Idea central para explicar el proyecto",
        "La aplicación no predice nubosidad visual. Clasifica la intensidad diaria de lluvia: sin lluvia, lluvia ligera o lluvia fuerte, utilizando variables meteorológicas de un día y el modelo entrenado.",
    )
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(26)
    font(p.add_run("Documento preparado para exposición académica y soporte de implementación"), size=11, color=GRAY, italic=True)
    doc.add_page_break()


def content(doc):
    new_heading(doc, "Cómo utilizar esta guía", 1)
    paragraph_text(doc, "Este documento explica qué construyó el equipo, por qué se tomó cada decisión, cómo funciona el código y cómo sustentarlo ante el docente. Puede leerse en orden para estudiar o utilizarse como apoyo durante la demostración.")
    add_table(
        doc,
        ["Sección", "Utilidad para la exposición"],
        [
            ("1 a 4", "Explicar el problema, los datos, el modelo y el proceso de elaboración."),
            ("5 a 7", "Explicar la arquitectura web y el código sin tener que leerlo línea por línea."),
            ("8", "Instalar, ejecutar y demostrar el sistema en vivo."),
            ("9", "Dominar los términos técnicos que podrían preguntar."),
            ("10 a 12", "Preparar diapositivas, reparto del equipo y respuestas a preguntas."),
        ],
        [1800, 7560],
    )

    new_heading(doc, "1. Qué problema resuelve el proyecto", 1)
    paragraph_text(doc, "Cartagena de Indias presenta variaciones diarias de precipitación que afectan actividades académicas, laborales y turísticas. El proyecto utiliza datos meteorológicos históricos para construir un clasificador capaz de estimar el nivel de lluvia correspondiente a un día cuando se conocen sus condiciones meteorológicas.")
    new_heading(doc, "1.1 Objetivo general explicado de forma sencilla", 2)
    paragraph_text(doc, "Crear una aplicación web que reciba datos de un día en Cartagena y consulte un modelo de inteligencia artificial entrenado en Weka para mostrar si el comportamiento se clasifica como sin lluvia, lluvia ligera o lluvia fuerte.")
    new_heading(doc, "1.2 Alcance correcto y limitación", 2)
    add_callout(
        doc,
        "Lo que sí hace",
        "Clasifica un día específico cuando se ingresan temperatura mínima, máxima y promedio, velocidad del viento, presión atmosférica y fecha.",
    )
    add_callout(
        doc,
        "Lo que todavía no hace",
        "No pronostica usando únicamente una fecha futura. Para eso una siguiente versión debe conectarse a una API de pronóstico que suministre automáticamente las variables del día seleccionado.",
        fill="FFF3E4",
        color="704A13",
    )

    new_heading(doc, "2. Datos y preparación del modelo", 1)
    new_heading(doc, "2.1 Fuente de datos", 2)
    paragraph_text(doc, "Los datos se obtuvieron de Meteostat para la estación 80022, correspondiente al Aeropuerto Rafael Núñez de Cartagena. El conjunto original contenía observaciones meteorológicas diarias entre 2021 y 2026.")
    new_heading(doc, "2.2 Variables utilizadas por el modelo final", 2)
    add_table(
        doc,
        ["Variable", "Significado", "Quién la proporciona"],
        [
            ("tavg", "Temperatura promedio del día, en °C.", "Usuario o fuente meteorológica"),
            ("tmin", "Temperatura mínima del día, en °C.", "Usuario o fuente meteorológica"),
            ("tmax", "Temperatura máxima del día, en °C.", "Usuario o fuente meteorológica"),
            ("wspd", "Velocidad promedio del viento, en km/h.", "Usuario o fuente meteorológica"),
            ("pres", "Presión atmosférica, en hPa.", "Usuario o fuente meteorológica"),
            ("mes", "Número del mes, de 1 a 12.", "La web lo calcula desde la fecha"),
            ("epoca", "Temporada seca, transición o húmeda.", "La web la calcula desde el mes"),
            ("clima_dia", "Clase que el modelo debe estimar.", "Salida del modelo"),
        ],
        [1250, 5240, 2870],
    )
    new_heading(doc, "2.3 Limpieza del dataset: paso a paso", 2)
    for text in [
        "Se descargó el conjunto histórico diario desde Meteostat.",
        "Se revisaron las columnas y se eliminaron aquellas sin información útil para el análisis: snow, wdir, wpgt y tsun estaban vacías en el archivo trabajado.",
        "Se conservaron variables meteorológicas utilizables: temperaturas, precipitación, viento y presión.",
        "Se agregaron mes y epoca para representar el patrón estacional de Cartagena.",
        "Se definió inicialmente la clase clima_dia utilizando la precipitación diaria.",
        "Antes del entrenamiento definitivo se eliminó prcp de los atributos de entrada, porque la clase había sido creada usando precisamente esa variable.",
        "Se exportó el conjunto final a formato ARFF, que es el archivo compatible con Weka.",
    ]:
        listed(doc, text, numbered=True)
    add_callout(
        doc,
        "Decisión crítica: evitar fuga de información",
        "Si el modelo recibe la precipitación como entrada y la clase también se define con esa precipitación, la respuesta es trivial y puede producir 100 % aparente. Al quitar prcp de las entradas, el modelo debe inferir la clase usando las demás condiciones meteorológicas; el resultado es más honesto para evaluación académica.",
        fill="FFF3E4",
        color="704A13",
    )

    new_heading(doc, "2.4 Significado real de las clases", 2)
    paragraph_text(doc, "Los nombres originales se conservan dentro del archivo de Weka para no romper el modelo entrenado, pero la interfaz muestra nombres que corresponden al criterio real de precipitación.")
    add_table(
        doc,
        ["Clase dentro de Weka", "Nombre mostrado al usuario", "Criterio con que se creó"],
        [
            ("soleado", "Sin lluvia", "Precipitación = 0 mm"),
            ("parcialmente_nublado", "Lluvia ligera", "Precipitación mayor a 0 y menor a 10 mm"),
            ("lluvioso", "Lluvia fuerte", "Precipitación igual o mayor a 10 mm"),
        ],
        [2550, 2900, 3910],
    )

    new_heading(doc, "3. Entrenamiento con Weka", 1)
    new_heading(doc, "3.1 Por qué se eligió J48", 2)
    paragraph_text(doc, "J48 es la implementación en Weka del algoritmo C4.5 para árboles de decisión. Se eligió porque clasifica datos, acepta variables numéricas y nominales, y permite explicar el resultado mediante reglas de decisión comprensibles para una sustentación académica.")
    new_heading(doc, "3.2 Procedimiento en Weka", 2)
    for text in [
        "Abrir Weka Explorer y seleccionar la pestaña Preprocess.",
        "Cargar el archivo clima_cartagena_v2.arff.",
        "Confirmar que el último atributo, clima_dia, esté seleccionado como Class.",
        "Ir a Classify y elegir trees > J48.",
        "Seleccionar 10-fold cross-validation para evaluar el rendimiento sin usar el mismo registro simultáneamente como entrenamiento y prueba.",
        "Registrar porcentaje de instancias clasificadas correctamente, Kappa, precisión, recall, F-measure y matriz de confusión.",
        "Después de evaluar, seleccionar Use training set para entrenar el modelo definitivo con todos los registros destinados al sistema.",
        "Hacer clic derecho sobre el resultado y elegir Save model para producir clima_cartagena_j48.model.",
    ]:
        listed(doc, text, numbered=True)
    new_heading(doc, "3.3 Qué deben decir sobre los resultados", 2)
    add_callout(
        doc,
        "Frase recomendada",
        "El primer ensayo presentaba una exactitud artificialmente perfecta porque incluía prcp, la misma variable utilizada para construir la clase. Corregimos la fuga de información, reentrenamos el modelo sin prcp y utilizamos el resultado corregido como medición válida del comportamiento predictivo.",
    )
    paragraph_text(doc, "En la exposición deben insertar los valores exactos obtenidos en la segunda corrida válida de Weka. No conviene afirmar cifras que no aparezcan en la captura o salida guardada del modelo.")

    new_heading(doc, "4. De Weka a una página web: arquitectura general", 1)
    paragraph_text(doc, "Weka guarda el modelo J48 en un archivo .model que es un objeto de Java. Flask está escrito en Python, por lo que Python no puede leer directamente ese archivo. La solución implementada utiliza un pequeño programa Java que carga el modelo y conversa con Flask.")
    add_table(
        doc,
        ["Paso", "Componente", "Qué ocurre"],
        [
            ("1", "Usuario / navegador", "Selecciona una fecha e ingresa las mediciones del día."),
            ("2", "JavaScript", "Envía los valores en segundo plano al endpoint /api/predict."),
            ("3", "Flask - Python", "Valida datos y calcula mes y época desde la fecha."),
            ("4", "Puente Java", "Construye un registro con el formato exacto esperado por Weka."),
            ("5", "Modelo J48", "Clasifica el registro y devuelve probabilidades por clase."),
            ("6", "Flask y JavaScript", "Traducen la clase y muestran el resultado en pantalla."),
        ],
        [850, 2150, 6360],
    )
    new_heading(doc, "4.1 Flujo que pueden dibujar en una diapositiva", 2)
    code_block(
        doc,
        "[Formulario web]\n"
        "      | fecha + variables meteorologicas\n"
        "      v\n"
        "[JavaScript fetch] -> [Flask /api/predict] -> [Puente Java] -> [Modelo J48 Weka]\n"
        "      ^                                                        |\n"
        "      |------------ resultado: intensidad y probabilidades -----|",
    )

    new_heading(doc, "5. Estructura del código implementado", 1)
    add_table(
        doc,
        ["Archivo o carpeta", "Responsabilidad principal"],
        [
            ("app.py", "Inicia Flask, valida datos, define rutas y presenta la traducción de resultados."),
            ("prediction_service.py", "Arranca y mantiene la comunicación entre Python y el proceso Java/Weka."),
            ("java_bridge/src/WekaPredictionService.java", "Carga el .model y ejecuta la clasificación real en Weka."),
            ("models/*.model y *.arff", "Modelo entrenado y estructura exacta de atributos utilizada al entrenar."),
            ("templates/index.html", "Formulario y contenedor visual de la respuesta."),
            ("static/css/styles.css", "Diseño gráfico, colores y adaptación a pantallas pequeñas."),
            ("static/js/app.js", "Captura el formulario, llama al backend y actualiza el resultado sin recargar."),
            ("scripts/setup_weka.ps1", "Descarga Weka y compila el puente Java."),
            ("tests/test_app.py", "Verifica reglas de temporada, respuesta diaria y validaciones."),
        ],
        [3300, 6060],
    )

    new_heading(doc, "6. Explicación del backend en Python", 1)
    new_heading(doc, "6.1 Diccionario de resultados visibles", 2)
    paragraph_text(doc, "El modelo devuelve los nombres usados durante el entrenamiento. Para mostrar el significado correcto, app.py contiene un diccionario que traduce esos nombres a mensajes de precipitación comprensibles.")
    code_block(
        doc,
        'DISPLAY_RESULTS = {\n'
        '    "soleado": {"label": "Sin lluvia"},\n'
        '    "parcialmente_nublado": {"label": "Lluvia ligera"},\n'
        '    "lluvioso": {"label": "Lluvia fuerte"}\n'
        '}',
    )
    new_heading(doc, "6.2 Función derive_epoca", 2)
    paragraph_text(doc, "Esta función toma el mes de la fecha seleccionada y entrega la categoría estacional idéntica a la usada en el ARFF. Así se evita pedir al usuario un dato que el sistema puede obtener automáticamente.")
    add_table(
        doc,
        ["Meses", "Época enviada al modelo"],
        [
            ("Diciembre, enero y febrero", "seca"),
            ("Marzo, abril y noviembre", "transicion"),
            ("Mayo a octubre", "humeda"),
        ],
        [4900, 4460],
    )
    new_heading(doc, "6.3 Validación de entradas", 2)
    paragraph_text(doc, "La función parse_features comprueba que exista una fecha, que cada dato sea numérico y que esté en un rango razonable. También impide un caso ilógico: que la temperatura promedio sea menor que la mínima o mayor que la máxima.")
    add_table(
        doc,
        ["Dato", "Rango admitido por la web"],
        [
            ("Temperatura promedio", "15 a 40 °C"),
            ("Temperatura mínima", "15 a 35 °C"),
            ("Temperatura máxima", "20 a 45 °C"),
            ("Velocidad del viento", "0 a 100 km/h"),
            ("Presión atmosférica", "970 a 1040 hPa"),
        ],
        [4000, 5360],
    )
    new_heading(doc, "6.4 Endpoints", 2)
    paragraph_text(doc, "Un endpoint es una dirección del servidor preparada para recibir o entregar información. En el sistema se utilizan tres rutas:")
    add_table(
        doc,
        ["Ruta", "Método", "Función"],
        [
            ("/", "GET", "Entrega la página del formulario."),
            ("/api/health", "GET", "Indica si el modelo Weka cargó correctamente."),
            ("/api/predict", "POST", "Recibe variables y devuelve la predicción en formato JSON."),
        ],
        [2050, 1300, 6010],
    )

    new_heading(doc, "7. Explicación de la integración Weka y del frontend", 1)
    new_heading(doc, "7.1 Por qué existe un puente Java", 2)
    paragraph_text(doc, "El archivo clima_cartagena_j48.model fue generado por Weka y está serializado en Java. El programa WekaPredictionService.java abre el modelo, abre la estructura ARFF y queda esperando registros enviados por Python. Esto permite usar el modelo real y no una copia manual de sus reglas.")
    new_heading(doc, "7.2 Proceso persistente", 2)
    paragraph_text(doc, "Cargar el modelo en cada clic sería lento. prediction_service.py inicia el proceso Java una vez al arrancar la aplicación. Mientras el servidor permanece encendido, cada solicitud solo envía un nuevo registro y recibe su clasificación.")
    new_heading(doc, "7.3 Frontend y solicitud asíncrona", 2)
    paragraph_text(doc, "El frontend está compuesto por HTML, CSS y JavaScript. El archivo app.js utiliza fetch para enviar el formulario al backend sin cambiar de página. Cuando recibe JSON, cambia el panel derecho, el texto y las barras de probabilidad.")
    code_block(
        doc,
        'fetch("/api/predict", {\n'
        '  method: "POST",\n'
        '  headers: {"Content-Type": "application/json"},\n'
        '  body: JSON.stringify(payload)\n'
        '});',
    )

    new_heading(doc, "8. Instalación, ejecución y demostración", 1)
    new_heading(doc, "8.1 Requisitos", 2)
    for item in [
        "Python 3 para ejecutar Flask.",
        "Java JDK 17 para compilar el puente y ejecutar Weka.",
        "El archivo del modelo .model y el archivo .arff incluidos en la carpeta models.",
        "Weka 3.8.6, descargado por el script de preparación.",
    ]:
        listed(doc, item)
    new_heading(doc, "8.2 Comandos para iniciar el proyecto", 2)
    code_block(
        doc,
        "cd C:\\proyectos\\InteligenciaArtificial\\sistema_prediccion_lluvia_cartagena\n"
        "powershell -ExecutionPolicy Bypass -File .\\scripts\\setup_weka.ps1\n"
        "powershell -ExecutionPolicy Bypass -File .\\scripts\\start.ps1\n"
        "# Abrir en el navegador: http://127.0.0.1:5000",
    )
    new_heading(doc, "8.3 Demostración en vivo recomendada", 2)
    for text in [
        "Abrir la página y señalar que la fecha representa el día a evaluar.",
        "Ingresar: fecha 2026-06-15, mínima 25.0, máxima 32.0, promedio 28.0, viento 12.3 y presión 1008.2.",
        "Pulsar Calcular predicción diaria.",
        "Explicar que el sistema calculó automáticamente mes = junio y época = húmeda.",
        "Mostrar que el modelo real devuelve Lluvia ligera para ese ejemplo y presenta su distribución de probabilidades.",
        "Realizar una prueba de validación escribiendo una temperatura promedio mayor que la máxima; mostrar que la web rechaza la entrada incoherente.",
    ]:
        listed(doc, text, numbered=True)
    new_heading(doc, "8.4 Qué demuestra esta prueba", 2)
    paragraph_text(doc, "La demostración confirma cuatro funciones: captura de datos en la interfaz, validación antes de predecir, comunicación con el servidor y ejecución del modelo J48 guardado en Weka.")

    new_heading(doc, "9. Glosario de palabras técnicas", 1)
    glossary = [
        ("Dataset", "Archivo que reúne registros usados para analizar o entrenar un modelo. En este proyecto contiene días de clima."),
        ("Registro o instancia", "Una fila del dataset; representa un día con sus mediciones y su clase."),
        ("Atributo o variable", "Una columna que describe el día, por ejemplo temperatura o presión."),
        ("Clase objetivo", "Respuesta que el modelo aprende a predecir; aquí es el nivel diario de lluvia."),
        ("Preprocesamiento", "Limpieza y transformación del dataset antes del entrenamiento."),
        ("Valor nulo", "Dato ausente o no registrado dentro del dataset."),
        ("ARFF", "Formato de archivo utilizado por Weka que declara atributos, clases y datos."),
        ("Weka", "Herramienta de minería de datos y aprendizaje automático usada para entrenar y exportar el modelo."),
        ("Algoritmo", "Procedimiento matemático que aprende patrones de datos."),
        ("J48", "Algoritmo de árbol de decisión disponible en Weka; genera decisiones a partir de condiciones."),
        ("Árbol de decisión", "Modelo que sigue preguntas sucesivas sobre variables hasta elegir una clase."),
        ("Entrenamiento", "Proceso mediante el cual el algoritmo aprende usando datos históricos."),
        ("Modelo .model", "Archivo que contiene el clasificador ya entrenado para reutilizarlo sin entrenar de nuevo."),
        ("Validación cruzada", "Evaluación que divide los datos en grupos para probar el modelo sobre ejemplos no usados en cada entrenamiento parcial."),
        ("Accuracy o exactitud", "Porcentaje total de registros clasificados correctamente."),
        ("Precisión", "De los casos predichos como una clase, cuántos eran realmente de esa clase."),
        ("Recall", "De los casos reales de una clase, cuántos detectó el modelo."),
        ("Matriz de confusión", "Tabla que muestra aciertos y errores entre clases reales y predichas."),
        ("Fuga de información", "Error en el que el modelo recibe un dato que revela directamente la respuesta."),
        ("Frontend", "Parte visual que utiliza el usuario: formulario, botones y resultados."),
        ("Backend", "Parte del servidor que valida, procesa y llama al modelo."),
        ("Flask", "Framework ligero de Python usado para crear el servidor web."),
        ("Endpoint", "Ruta del backend que ofrece una función, como /api/predict."),
        ("API", "Mecanismo para que dos programas intercambien información de forma definida."),
        ("JSON", "Formato de texto utilizado para enviar datos entre navegador y servidor."),
        ("fetch", "Función de JavaScript que consulta el backend sin recargar la página."),
        ("Java", "Lenguaje requerido para ejecutar el modelo guardado por Weka."),
        ("Proceso persistente", "Programa que se mantiene cargado para atender varias predicciones rápidamente."),
        ("JDK", "Paquete de Java que permite ejecutar y compilar el puente del proyecto."),
        ("Prueba automatizada", "Código que comprueba automáticamente que una función continúe comportándose bien."),
    ]
    add_table(doc, ["Término", "Explicación sencilla"], glossary, [2400, 6960])

    new_heading(doc, "10. Cómo exponer el proyecto", 1)
    new_heading(doc, "10.1 Orden sugerido de diapositivas", 2)
    slides = [
        ("1. Portada", "Nombre del sistema, integrantes y contexto de Cartagena."),
        ("2. Problema", "Necesidad de clasificar lluvia diaria y utilidad local."),
        ("3. Datos", "Meteostat, estación 80022, período y variables."),
        ("4. Limpieza", "Columnas eliminadas, creación de clase y corrección de fuga de información."),
        ("5. Modelo", "Weka, J48, evaluación válida y archivo .model."),
        ("6. Arquitectura", "Formulario -> Flask -> Java/Weka -> resultado."),
        ("7. Demostración", "Predicción real y validación de error."),
        ("8. Conclusiones", "Logros, limitaciones y mejora con API meteorológica."),
    ]
    add_table(doc, ["Diapositiva", "Qué explicar"], slides, [2050, 7310])
    new_heading(doc, "10.2 Reparto para tres estudiantes", 2)
    add_table(
        doc,
        ["Integrante", "Parte sugerida", "Mensaje principal"],
        [
            ("Ismael Luna Pascuales", "Introducción, problema y datos", "Por qué el proyecto es útil y de dónde vienen los registros."),
            ("Jandri Ortiz Pino", "Limpieza, clase y entrenamiento Weka", "Cómo se evitó el error de prcp y por qué J48 es defendible."),
            ("Jairo Valderrama", "Código, demostración y conclusiones", "Cómo la web consume el modelo real y qué mejora sigue."),
        ],
        [2150, 3000, 4210],
    )
    new_heading(doc, "10.3 Guion oral breve", 2)
    add_callout(
        doc,
        "Inicio",
        "Nuestro proyecto es un sistema web para clasificar la intensidad diaria de lluvia en Cartagena. Usamos datos históricos reales de Meteostat y un modelo J48 entrenado en Weka.",
    )
    add_callout(
        doc,
        "Decisión metodológica clave",
        "La clase se había creado con precipitación; por eso no incluimos precipitación como dato de entrada del modelo definitivo. Así evitamos que el algoritmo conozca la respuesta de antemano.",
    )
    add_callout(
        doc,
        "Demostración",
        "El usuario ingresa las condiciones de un día. La web calcula mes y época, Flask valida, Java consulta el modelo Weka y la interfaz presenta el nivel de lluvia estimado.",
    )
    add_callout(
        doc,
        "Cierre",
        "El prototipo cumple la integración real con Weka. Como trabajo futuro, conectaremos una API meteorológica para cargar automáticamente las condiciones previstas según la fecha elegida.",
    )

    new_heading(doc, "11. Preguntas posibles del docente y respuestas", 1)
    questions = [
        ("¿Por qué cambiaron 'soleado' por 'sin lluvia'?", "Porque la clase original se generó mediante precipitación, no mediante una medición de nubosidad. La interfaz muestra el significado científicamente correcto."),
        ("¿La fecha sola permite pronosticar?", "No. La fecha solo determina mes y época. Se requieren las variables meteorológicas del día o una API futura que las proporcione."),
        ("¿Por qué no usaron precipitación como entrada?", "Porque precipitación fue la variable usada para definir la clase; incluirla genera fuga de información y una precisión artificial."),
        ("¿Por qué J48?", "Es interpretable, compatible con Weka y adecuado para clasificación con variables numéricas y nominales."),
        ("¿El modelo se ejecuta realmente en la web?", "Sí. Flask envía cada registro a un puente Java que carga el archivo .model producido por Weka y devuelve la clasificación."),
        ("¿Qué significa la probabilidad mostrada?", "Es la distribución que devuelve el clasificador para las clases disponibles; indica el grado de preferencia del modelo, no una garantía meteorológica."),
        ("¿Cómo mejorarían el sistema?", "Añadiendo datos como humedad y nubosidad, comparando otros modelos y conectando una API de pronóstico."),
    ]
    add_table(doc, ["Pregunta", "Respuesta defendible"], questions, [3420, 5940])

    new_heading(doc, "12. Evidencias y checklist de entrega", 1)
    new_heading(doc, "12.1 Evidencias disponibles", 2)
    for item in [
        "Dataset limpio: dataset_cartagena_limpio.xlsx.",
        "Dataset para Weka: clima_cartagena_v2.arff.",
        "Modelo entrenado: clima_cartagena_j48.model.",
        "Aplicación web: carpeta sistema_prediccion_lluvia_cartagena.",
        "Endpoint comprobado: /api/health responde ready = true y /api/predict devuelve clases del modelo.",
        "Pruebas ejecutadas: cálculo de época, predicción de contrato y validación de temperaturas.",
    ]:
        listed(doc, item)
    new_heading(doc, "12.2 Checklist antes de exponer", 2)
    for item in [
        "Abrir la aplicación antes de iniciar la exposición y confirmar que carga.",
        "Guardar una captura de la salida válida de Weka con sus métricas exactas.",
        "Tener el ejemplo de demostración escrito para no improvisar datos.",
        "Explicar siempre que el resultado es intensidad de lluvia, no nubosidad.",
        "Tener lista la respuesta sobre fuga de información y eliminación de prcp.",
        "Practicar el cambio de turno entre los tres integrantes.",
    ]:
        listed(doc, item)
    add_callout(
        doc,
        "Conclusión final para el informe",
        "Se desarrolló una aplicación web funcional que integra un modelo J48 entrenado en Weka para clasificar la intensidad diaria de lluvia en Cartagena. El sistema procesa variables meteorológicas, calcula componentes estacionales, valida entradas y presenta el resultado del modelo en tiempo real. La metodología fue ajustada para evitar fuga de información y mantener una interpretación coherente con la variable de precipitación.",
    )

    new_heading(doc, "Fuentes del proyecto", 1)
    paragraph_text(doc, "Meteostat. (s. f.). Historical weather and climate data: Station 80022, Cartagena. https://meteostat.net/es/station/80022")
    paragraph_text(doc, "The University of Waikato. (s. f.). Weka 3: Machine learning software in Java. https://www.cs.waikato.ac.nz/ml/weka/")
    paragraph_text(doc, "Hall, M., Frank, E., Holmes, G., Pfahringer, B., Reutemann, P., & Witten, I. H. (2009). The WEKA data mining software: An update. SIGKDD Explorations, 11(1), 10-18.")


def build():
    doc = Document()
    configure_document(doc)
    cover(doc)
    content(doc)
    doc.core_properties.title = "Guía técnica y de sustentación - Sistema de Predicción Diaria de Lluvia en Cartagena"
    doc.core_properties.author = "Ismael Luna Pascuales; Jandri Ortiz Pino; Jairo Valderrama"
    doc.core_properties.subject = "Documentación del código, proceso y guion de exposición"
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
