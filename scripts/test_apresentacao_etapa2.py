"""Testa a atualização OOXML do deck, os caches dos gráficos e a declaração de IA."""
from __future__ import annotations

import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import atualizar_apresentacao_etapa2 as update


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "presentation/etapa2/CMP223-Etapa2-fonte.pptx"
FINAL = ROOT / "presentation/etapa2/CMP223-Etapa2-Parcial.pptx"
DATA = ROOT / "presentation/etapa2/dados-graficos.json"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
C = "http://schemas.openxmlformats.org/drawingml/2006/chart"


class PresentationTests(unittest.TestCase):
    def test_current_deck_has_thirteen_slides_and_visible_chart_images(self):
        with zipfile.ZipFile(FINAL) as archive:
            presentation = ET.fromstring(archive.read("ppt/presentation.xml"))
            self.assertEqual(len(presentation.findall(f".//{{{P}}}sldId")), 13)
            for slide_no in (6, 7):
                slide = ET.fromstring(archive.read(f"ppt/slides/slide{slide_no}.xml"))
                image = next(pic for pic in slide.findall(f".//{{{P}}}pic")
                             if pic.find(f".//{{{P}}}cNvPr").get("name", "").startswith("Gráfico"))
                rel_id = image.find(f".//{{{A}}}blip").get(f"{{{update.R}}}embed")
                rels = ET.fromstring(archive.read(f"ppt/slides/_rels/slide{slide_no}.xml.rels"))
                target = next(r.get("Target") for r in rels if r.get("Id") == rel_id)
                self.assertTrue(archive.read(target.lstrip("/")).startswith(b"\x89PNG\r\n\x1a\n"))

    def test_deck_has_updated_values_and_complete_ai_declaration(self):
        data = json.loads(DATA.read_text())
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "presentation.pptx"
            update.build(SOURCE, output, DATA)
            with zipfile.ZipFile(output) as archive:
                presentation = ET.fromstring(archive.read("ppt/presentation.xml"))
                self.assertEqual(len(presentation.findall(f".//{{{P}}}sldId")), 13)
                themes = [ET.fromstring(archive.read(name)) for name in archive.namelist()
                          if name.startswith("ppt/") and "/theme/" in name and name.endswith(".xml")]
                self.assertTrue(themes)
                self.assertTrue(all(font.get("typeface") == "Arial"
                                    for theme in themes
                                    for font in theme.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}latin")))
                slide13 = ET.fromstring(archive.read("ppt/slides/slide13.xml"))
                text = "\n".join(update.shape_text(shape) for shape in slide13.findall(f".//{{{P}}}sp"))
                self.assertIn("ChatGPT/Codex (OpenAI)", text)
                self.assertIn("Claude Code/Cowork", text)
                self.assertIn("Perplexity", text)
                self.assertIn("Projeto.pdf", text)
                self.assertIn("Nenhuma medição gerada por IA", text)
                self.assertIn("Revisão final do autor pendente", text)
                self.assertIn("ppt/notesSlides/notesSlide13.xml", archive.namelist())
                for slide_no, direction in ((6, "h2d"), (7, "d2h")):
                    slide = ET.fromstring(archive.read(f"ppt/slides/slide{slide_no}.xml"))
                    image = next(pic for pic in slide.findall(f".//{{{P}}}pic")
                                 if pic.find(f".//{{{P}}}cNvPr").get("name", "").startswith("Gráfico"))
                    self.assertIsNotNone(image)
                    description = image.find(f".//{{{P}}}cNvPr").get("descr")
                    self.assertIn("sem intervalos de confiança", description)
                    rels = ET.fromstring(archive.read(f"ppt/slides/_rels/slide{slide_no}.xml.rels"))
                    target = next(r.get("Target") for r in rels
                                  if r.get("Id") == image.find(f".//{{{A}}}blip").get(f"{{{update.R}}}embed"))
                    image_part = target.lstrip("/")
                    self.assertTrue(archive.read(image_part).startswith(b"\x89PNG\r\n\x1a\n"))
                for number, direction in ((1, "H2D"), (2, "D2H")):
                    chart = ET.fromstring(archive.read(f"ppt/slides/charts/chart{number}.xml"))
                    series = chart.findall(f".//{{{C}}}ser")
                    self.assertEqual(len(series), 2)
                    for row in series:
                        name = row.find(f"{{{C}}}tx/{{{C}}}v").text
                        categories = [x.text for x in row.findall(f"{{{C}}}cat/{{{C}}}strLit/{{{C}}}pt/{{{C}}}v")]
                        values = [float(x.text) for x in row.findall(f"{{{C}}}val/{{{C}}}numLit/{{{C}}}pt/{{{C}}}v")]
                        self.assertEqual(categories, data["categories"])
                        self.assertEqual(values, data["data"][direction][name])


if __name__ == "__main__":
    unittest.main()
