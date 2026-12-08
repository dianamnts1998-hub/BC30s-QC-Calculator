import streamlit as st
from datetime import datetime
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import cm

# ---------------------------------------------------------
# BC-30s QC Calculator | Control normal
# Cálculo matemático de promedios y factores porcentuales.
# ---------------------------------------------------------

st.set_page_config(
    page_title="BC-30s QC Calculator",
    page_icon="🧪",
    layout="centered"
)

OBJETIVOS = {
    "WBC": 7.7,
    "RBC": 4.58,
    "HGB": 13.7,
    "MCV": 85.9,
    "PLT": 251.0
}

st.title("🧪 BC-30s QC Calculator")
st.caption("Calculadora de promedios y factores porcentuales · Control normal")

st.subheader("1. Identificación del centro de salud")
centro = st.text_input(
    "CENTRO DE SALUD:",
    placeholder="Escribe el nombre del centro de salud"
)

st.subheader("2. Captura de los cinco procesamientos")
st.info(
    "Introduce los cinco resultados del control normal para cada parámetro. "
    "Usa punto o coma decimal. No ingreses resultados de pacientes."
)

with st.form("formulario_control"):
    datos = {}

    for parametro, objetivo in OBJETIVOS.items():
        st.markdown(f"**{parametro}**  ·  Valor objetivo: `{objetivo:g}`")
        columnas = st.columns(5)
        valores = []
        for i, columna in enumerate(columnas, start=1):
            with columna:
                valor = st.number_input(
                    f"{parametro} {i}",
                    min_value=0.0,
                    value=0.0,
                    step=0.01,
                    format="%.2f",
                    key=f"{parametro}_{i}"
                )
                valores.append(valor)
        datos[parametro] = valores
        st.divider()

    calcular = st.form_submit_button(
        "Calcular resultados",
        type="primary",
        use_container_width=True
    )

def crear_pdf(nombre_centro, resultados, lecturas):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm
    )

    estilos = getSampleStyleSheet()
    titulo = ParagraphStyle(
        "TituloCentro",
        parent=estilos["Title"],
        alignment=TA_CENTER,
        fontSize=16,
        leading=20,
        spaceAfter=6
    )
    subtitulo = ParagraphStyle(
        "Subtitulo",
        parent=estilos["Normal"],
        alignment=TA_CENTER,
        fontSize=10,
        textColor=colors.HexColor("#555555"),
        spaceAfter=14
    )
    encabezado = ParagraphStyle(
        "Encabezado",
        parent=estilos["Heading2"],
        fontSize=11,
        spaceBefore=8,
        spaceAfter=7
    )

    elementos = [
        Paragraph("CENTRO DE SALUD: " + nombre_centro.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"), titulo),
        Paragraph("REPORTE DE CÁLCULO · CONTROL NORMAL · MINDRAY BC-30s", subtitulo),
        Paragraph("Fecha y hora de generación: " + datetime.now().strftime("%d/%m/%Y %H:%M"), estilos["Normal"]),
        Spacer(1, 10),
        Paragraph("Resultados", encabezado)
    ]

    tabla_datos = [[
        "Parámetro", "Objetivo", "Promedio (5)", "Factor (%)"
    ]]
    for parametro, info in resultados.items():
        tabla_datos.append([
            parametro,
            f'{info["objetivo"]:g}',
            f'{info["promedio"]:.2f}',
            f'{info["porcentaje"]:.2f}%'
        ])

    tabla = Table(tabla_datos, colWidths=[3.2*cm, 3.0*cm, 4.0*cm, 3.5*cm])
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#AAB4BF")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F4F7")]),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    elementos.extend([tabla, Spacer(1, 12), Paragraph("Detalle de los cinco procesamientos", encabezado)])

    detalle = [["Parámetro", "1", "2", "3", "4", "5"]]
    for parametro, valores in lecturas.items():
        detalle.append([parametro] + [f"{v:.2f}" for v in valores])

    tabla_detalle = Table(detalle, colWidths=[3.2*cm] + [2.1*cm]*5)
    tabla_detalle.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#52677E")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#AAB4BF")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F4F7")]),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    elementos.extend([
        tabla_detalle,
        Spacer(1, 14),
        Paragraph(
            "Método de cálculo: promedio = suma de los cinco procesamientos ÷ 5. "
            "Factor porcentual = (valor objetivo × 100) ÷ promedio.",
            estilos["BodyText"]
        ),
        Spacer(1, 6),
        Paragraph(
            "Nota: este reporte documenta cálculos matemáticos. La interpretación, "
            "aceptación del control y cualquier ajuste o calibración deben realizarse "
            "conforme al inserto del material de control, las instrucciones vigentes "
            "del fabricante y el procedimiento autorizado del laboratorio.",
            ParagraphStyle("Nota", parent=estilos["BodyText"], fontSize=8, leading=11,
                           textColor=colors.HexColor("#555555"))
        )
    ])

    doc.build(elementos)
    buffer.seek(0)
    return buffer.getvalue()

if calcular:
    if not centro.strip():
        st.error("Escribe el nombre del centro de salud antes de calcular.")
    else:
        faltantes = [
            f"{p} {i}"
            for p, valores in datos.items()
            for i, v in enumerate(valores, start=1)
            if v <= 0
        ]

        if faltantes:
            st.error("Completa los cinco valores mayores que cero para cada parámetro.")
        else:
            resultados = {}
            for parametro, valores in datos.items():
                promedio = sum(valores) / 5
                porcentaje = (OBJETIVOS[parametro] * 100) / promedio
                resultados[parametro] = {
                    "objetivo": OBJETIVOS[parametro],
                    "promedio": promedio,
                    "porcentaje": porcentaje
                }

            st.success("Cálculos realizados.")
            st.subheader("3. Resultados · Control normal")
            st.markdown(f"**CENTRO DE SALUD:** {centro.strip()}")

            encabezados = st.columns(4)
            encabezados[0].markdown("**Parámetro**")
            encabezados[1].markdown("**Promedio**")
            encabezados[2].markdown("**Objetivo**")
            encabezados[3].markdown("**Factor**")

            for parametro, info in resultados.items():
                c = st.columns(4)
                c[0].write(parametro)
                c[1].write(f'{info["promedio"]:.2f}')
                c[2].write(f'{info["objetivo"]:g}')
                c[3].write(f'{info["porcentaje"]:.2f}%')

            pdf = crear_pdf(centro.strip(), resultados, datos)
            nombre_archivo = "Reporte_BC30s_Control_Normal.pdf"
            st.download_button(
                "📄 Descargar reporte PDF",
                data=pdf,
                file_name=nombre_archivo,
                mime="application/pdf",
                use_container_width=True
            )

st.caption(
    "Herramienta de apoyo para cálculos. Verifica los valores objetivo y el "
    "procedimiento aplicable antes de utilizar los resultados en decisiones de laboratorio."
)
