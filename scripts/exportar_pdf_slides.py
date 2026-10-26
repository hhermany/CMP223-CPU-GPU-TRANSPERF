#!/usr/bin/env python3
"""Export the exact final slide renders to PDF, retaining searchable OOXML text."""
import argparse
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET

from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pptx',required=True,type=Path)
    p.add_argument('--renders',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    a=p.parse_args()
    if a.output.exists():raise ValueError('Use a fresh PDF output')
    font=Path('/System/Library/Fonts/Supplemental/Arial.ttf')
    pdfmetrics.registerFont(TTFont('SlideArial',str(font)))
    ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
        'p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
    c=canvas.Canvas(str(a.output),pagesize=(960,540),pageCompression=1)
    c.setTitle('CMP223 — Etapa 2 — 10 minutos')
    c.setAuthor('Henrique Hermany — PPGC/UFRGS')
    c.setSubject('10 slides; resultados preliminares e evolução da Etapa 1 para 2')
    with ZipFile(a.pptx) as z:
        count=len(ET.fromstring(z.read('ppt/presentation.xml')).find('p:sldIdLst',ns))
        if count!=10:raise ValueError('Expected exactly ten slides')
        for i in range(1,count+1):
            image=a.renders/f'slide-{i:02}.png'
            with Image.open(image) as im:
                if im.size!=(2560,1440):raise ValueError('Expected 2560×1440 source render')
            c.drawImage(str(image),0,0,width=960,height=540)
            # Invisible search/accessibility text comes exclusively from final
            # native slide text and tables. It introduces no new slide content.
            xml=ET.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
            words=[''.join(p.itertext()) for p in xml.findall('.//a:t',ns)]
            hidden=c.beginText(40,510);hidden.setTextRenderMode(3)
            hidden.setFont('SlideArial',8);hidden.setLeading(10)
            for value in words:
                for line in value.splitlines():hidden.textLine(line)
            c.drawText(hidden)
            c.bookmarkPage(f'slide-{i}')
            title=words[1] if len(words)>1 else f'Slide {i}'
            c.addOutlineEntry(f'{i}. {title}',f'slide-{i}',level=0)
            c.showPage()
    c.save()


if __name__=='__main__':main()
