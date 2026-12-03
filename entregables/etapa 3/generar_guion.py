"""Genera Guion_Presentacion.docx a partir de Guion_Presentacion.md.

Uso: python generar_guion.py Guion_Presentacion.md Guion_Presentacion.docx
Para el PDF: soffice --headless --convert-to pdf Guion_Presentacion.docx
"""
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# Colores de marca, oscurecidos para leerse sobre papel blanco.
COLORES = {'bairon': '9A5600', 'andre': '3F7300', 'joe': '1767A0'}
GRIS = '5F625B'
NOMBRES = {'bairon': 'Bairon Tapia', 'andre': 'Andresaint Antoine', 'joe': 'Joe Fernández'}


def rgb(h):
    return RGBColor.from_string(h)


def sombrear(celda, color):
    tc = celda._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    tc.append(shd)


def borde_izquierdo(parrafo, color):
    ppr = parrafo._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    left = OxmlElement('w:left')
    for k, v in (('val', 'single'), ('sz', '18'), ('space', '8'), ('color', color)):
        left.set(qn(f'w:{k}'), v)
    bdr.append(left)
    ppr.append(bdr)


def texto(parrafo, s, color=None, size=None, base_italic=False):
    """Agrega texto con **negrita** y [acciones] (en cursiva y color, no se leen)."""
    for parte in re.split(r'(\*\*.+?\*\*|\[[^\]]+\])', s):
        if not parte:
            continue
        if parte.startswith('**'):
            r = parrafo.add_run(parte[2:-2]); r.bold = True
        elif parte.startswith('['):
            r = parrafo.add_run(f'[{parte[1:-1]}]')
            r.italic = True
            r.font.color.rgb = rgb(color or GRIS)
            r.font.size = Pt((size or 13) - 2)
            continue
        else:
            r = parrafo.add_run(parte)
        r.italic = base_italic
        if size:
            r.font.size = Pt(size)


def leer(md):
    t = open(md, encoding='utf-8').read()
    bloques, hablante = [], None
    for bloque in re.split(r'\n(?=#{2,3} )', t):
        lineas = bloque.strip().splitlines()
        cab = lineas[0]
        m = re.match(r'## (\w+) — .*?\((\d+:\d+)–(\d+:\d+)\)', cab)
        if m:
            hablante = m.group(1).lower()
            bloques.append(dict(tipo='hablante', sp=hablante, cab=cab[3:]))
            cuerpo = '\n'.join(lineas[1:])
            if cuerpo.strip().startswith('>'):  # sección sin subtítulos (cierre de Andre)
                bloques.append(dict(tipo='diapo', sp=hablante, cab='Diapositivas 11 y 12 · Bibliografía y cierre '
                                    f'({m.group(2)}–{m.group(3)})', cuerpo=cuerpo.split('\n---')[0]))
            continue
        if cab.startswith('### '):
            bloques.append(dict(tipo='diapo', sp=hablante, cab=cab[4:], cuerpo='\n'.join(lineas[1:]).split('\n---')[0]))
        elif cab.startswith('## '):
            bloques.append(dict(tipo='extra', cab=cab[3:], cuerpo='\n'.join(lineas[1:])))
    intro = t.split('\n## ')[0]
    return intro, bloques


def parrafos(cuerpo):
    """Separa el cuerpo en párrafos hablados (>) y notas."""
    for p in re.split(r'\n\s*\n|\n>\s*\n', cuerpo.strip()):
        p = p.strip()
        if not p or p == '---':
            continue
        if p.startswith('>'):
            yield 'dice', ' '.join(l.lstrip('>').strip() for l in p.splitlines()).strip()
        else:
            yield 'nota', ' '.join(l.strip() for l in p.splitlines())


def tabla_md(doc, lineas, ancho_cols):
    filas = [[c.strip() for c in l.strip().strip('|').split('|')] for l in lineas
             if l.strip().startswith('|') and not re.match(r'^\|[-| ]+\|$', l.strip())]
    tabla = doc.add_table(rows=len(filas), cols=len(filas[0]))
    tabla.style = 'Table Grid'
    tabla.autofit = False
    for j, w in enumerate(ancho_cols):
        tabla.columns[j].width = Cm(w)
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, fila in enumerate(filas):
        for j, valor in enumerate(fila):
            celda = tabla.cell(i, j)
            celda.width = Cm(ancho_cols[j])
            p = celda.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            if i == 0:
                sombrear(celda, '2B2D28')
                r = p.add_run(valor); r.bold = True; r.font.color.rgb = rgb('FFFFFF'); r.font.size = Pt(10.5)
            else:
                clave = valor.lower()
                texto(p, valor, size=10.5)
                if clave in COLORES:
                    for r in p.runs:
                        r.bold = True; r.font.color.rgb = rgb(COLORES[clave])
    doc.add_paragraph()


def generar(md, salida):
    intro, bloques = leer(md)
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for lado in ('left_margin', 'right_margin'):
        setattr(sec, lado, Cm(2))
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    normal = doc.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(13)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.2

    pie = sec.footer.paragraphs[0]
    r = pie.add_run('EcoConsumo · Guion de la presentación · 03-12-2026')
    r.font.size = Pt(9); r.font.color.rgb = rgb(GRIS)

    lineas_intro = intro.strip().splitlines()
    h = doc.add_paragraph()
    r = h.add_run(lineas_intro[0].lstrip('# ')); r.bold = True; r.font.size = Pt(24)
    tabla, resto = [], []
    for l in lineas_intro[1:]:
        (tabla if l.strip().startswith('|') else resto).append(l)
    for p in '\n'.join(resto).split('\n\n'):
        if p.strip() and p.strip() != '---':
            texto(doc.add_paragraph(), ' '.join(x.strip() for x in p.strip().splitlines()), size=12)
    tabla_md(doc, tabla, [4.6, 2.4, 2.2, 2, 2.4])
    texto(doc.add_paragraph(), 'Cada integrante empieza su parte en una página nueva.', size=11)

    for b in bloques:
        if b['tipo'] == 'hablante':
            p = doc.add_paragraph()
            p.paragraph_format.page_break_before = True
            r = p.add_run(b['cab'].replace(b['cab'].split(' — ')[0], NOMBRES[b['sp']], 1))
            r.bold = True; r.font.size = Pt(20); r.font.color.rgb = rgb(COLORES[b['sp']])
        elif b['tipo'] == 'diapo':
            m = re.match(r'(.*?) \((\d+:\d+)–(\d+:\d+)\)', b['cab'])
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(f'{m.group(2)}   '); r.bold = True; r.font.size = Pt(15)
            r.font.color.rgb = rgb(COLORES[b['sp']])
            r = p.add_run(m.group(1)); r.bold = True; r.font.size = Pt(15)
            r = p.add_run(f'   hasta {m.group(3)}'); r.font.size = Pt(10); r.font.color.rgb = rgb(GRIS)
            for tipo, s in parrafos(b['cuerpo']):
                p = doc.add_paragraph()
                if tipo == 'dice':
                    borde_izquierdo(p, COLORES[b['sp']])
                    p.paragraph_format.left_indent = Cm(0.4)
                    texto(p, s, color=COLORES[b['sp']], size=14)
                else:
                    p.paragraph_format.left_indent = Cm(0.4)
                    texto(p, s, size=11)
                    for r in p.runs:
                        r.font.color.rgb = rgb(GRIS)
        else:
            p = doc.add_paragraph()
            p.paragraph_format.page_break_before = b['cab'].startswith('Control')
            p.paragraph_format.space_before = Pt(10)
            r = p.add_run(b['cab']); r.bold = True; r.font.size = Pt(17)
            lineas = b['cuerpo'].strip().splitlines()
            if any(l.startswith('|') for l in lineas):
                tabla_md(doc, lineas, [5, 2, 9])
            else:
                for item in re.split(r'\n- ', '\n' + b['cuerpo'].strip()):
                    if item.strip():
                        texto(doc.add_paragraph(style='List Bullet'),
                              ' '.join(x.strip() for x in item.splitlines()), size=12)
    doc.save(salida)


if __name__ == '__main__':
    generar(sys.argv[1], sys.argv[2])
    print('ok')
