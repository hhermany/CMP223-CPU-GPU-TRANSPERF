"""Verifica o deck condensado, seus dados, figuras e transparência."""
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
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"


def deck_slides(archive: zipfile.ZipFile) -> list[str]:
    presentation = ET.fromstring(archive.read("ppt/presentation.xml"))
    rels = ET.fromstring(archive.read("ppt/_rels/presentation.xml.rels"))
    targets = {rel.get("Id"): rel.get("Target") for rel in rels}
    return [targets[item.get(f"{{{update.R}}}id")]
            for item in presentation.findall(f".//{{{P}}}sldId")]


def shape_texts(archive: zipfile.ZipFile, target: str) -> list[str]:
    slide = ET.fromstring(archive.read(target.lstrip("/")))
    return [update.shape_text(shape) for shape in slide.findall(f".//{{{P}}}sp")]


class PresentationTests(unittest.TestCase):
    def test_final_deck_has_nine_slides_in_presentation_order(self):
        expected = [
            "/ppt/slides/slide1.xml", "/ppt/slides/slide2.xml", "/ppt/slides/slide3.xml",
            "/ppt/slides/slide5.xml", "/ppt/slides/slide6.xml", "/ppt/slides/slide14.xml",
            "/ppt/slides/slide11.xml", "/ppt/slides/slide12.xml", "/ppt/slides/slide13.xml",
        ]
        with zipfile.ZipFile(FINAL) as archive:
            self.assertEqual(deck_slides(archive), expected)
            self.assertIn(b"<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"",
                          archive.read("[Content_Types].xml"))
            method = " ".join(shape_texts(archive, expected[2]))
            for phrase in ("160 condições", "ordem aleatória/seed registrada", "5 aquecimentos excluídos",
                           "sincronização final", "conclusão no host", "GB/s decimais"):
                self.assertIn(phrase, method)
            provenance = " ".join(shape_texts(archive, expected[3]))
            self.assertIn("Job Slurm 833139", provenance)
            self.assertIn("análise de uma campanha Tupi4", provenance)
            self.assertIn("não reexecuta a coleta física nem o estudo completo", provenance)
            opening = " ".join(shape_texts(archive, expected[0]))
            self.assertIn("Transferência RAM → GPU", opening)
            self.assertIn("reexecução analítica parcial", opening)
            self.assertNotIn("GPURAM", opening)

    def test_calibration_chart_shows_volume_direction_pattern_and_limits(self):
        summary_path = ROOT / "manuscript/evidence/calibration-20261025/analysis/calibration-block1-memory-contrasts-20261025.json"
        labels, series = update.calibration_interaction_series(summary_path)
        self.assertEqual(len(labels), 10)
        self.assertLess(series["H2D"][3], 1)
        self.assertGreater(series["H2D"][4], 1)
        self.assertTrue(all(value > 1 for value in series["D2H"]))
        with zipfile.ZipFile(FINAL) as archive:
            slide = ET.fromstring(archive.read("ppt/slides/slide14.xml"))
            shapes = slide.findall(f".//{{{P}}}sp")
            text = "\n".join(update.shape_text(shape) for shape in shapes)
            for phrase in ("Memória pinned × pageable", "40 contrastes por ponto",
                           "H2D: mediana <1 até 64 KiB", "D2H: >1 em todos os volumes",
                           "J=1 por host", "48.000 tempos", "fora da base principal"):
                self.assertIn(phrase, text)
            pictures = slide.findall(f".//{{{P}}}pic")
            chart = next(pic for pic in pictures
                         if pic.find(f".//{{{P}}}cNvPr").get("name") == "stage2-calibration-interaction.png")
            description = chart.find(f".//{{{P}}}cNvPr").get("descr")
            self.assertIn("40 contrastes dependentes", description)
            self.assertIn("sem intervalo de confiança entre jobs", description)
            rel_id = chart.find(f".//{{{A}}}blip").get(f"{{{update.R}}}embed")
            rels = ET.fromstring(archive.read("ppt/slides/_rels/slide14.xml.rels"))
            target = next(rel.get("Target") for rel in rels if rel.get("Id") == rel_id)
            self.assertTrue(archive.read(target.lstrip("/")).startswith(b"\x89PNG\r\n\x1a\n"))

    def test_combined_main_chart_is_linked_and_claim_is_qualified(self):
        with zipfile.ZipFile(FINAL) as archive:
            slide = ET.fromstring(archive.read("ppt/slides/slide6.xml"))
            images = [pic for pic in slide.findall(f".//{{{P}}}pic")
                      if pic.find(f".//{{{P}}}cNvPr").get("name") == "Gráficos H2D e D2H combinados"]
            self.assertEqual(len(images), 1)
            image = images[0]
            metadata = image.find(f".//{{{P}}}cNvPr")
            self.assertEqual(metadata.get("name"), "Gráficos H2D e D2H combinados")
            self.assertIn("sem intervalos de confiança", metadata.get("descr"))
            rel_id = image.find(f".//{{{A}}}blip").get(f"{{{update.R}}}embed")
            rels = ET.fromstring(archive.read("ppt/slides/_rels/slide6.xml.rels"))
            target = next(rel.get("Target") for rel in rels if rel.get("Id") == rel_id)
            self.assertTrue(archive.read(target.lstrip("/")).startswith(b"\x89PNG\r\n\x1a\n"))
            calibration = ET.fromstring(archive.read("ppt/slides/slide14.xml"))
            self.assertEqual(len(calibration.findall(f".//{{{P}}}pic")), 2)  # logo e gráfico

    def test_build_preserves_ai_disclosure_and_explains_stage2_n_and_j(self):
        data = json.loads(DATA.read_text())
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "presentation.pptx"
            update.build(SOURCE, output, DATA)
            with zipfile.ZipFile(output) as archive:
                slides = deck_slides(archive)
                self.assertEqual(len(slides), 9)
                ai_text = " ".join(shape_texts(archive, slides[8]))
                for phrase in ("ChatGPT/Codex", "Claude Code/Cowork", "Perplexity",
                               "Projeto.pdf", "nenhuma medição foi gerada por IA"):
                    self.assertIn(phrase, ai_text)
                status = " ".join(shape_texts(archive, slides[7]))
                self.assertIn("Resultados parciais e limites da Etapa 2", status)
                self.assertIn("N=30 repetições por condição", status)
                self.assertIn("4.800 medidas/job", status)
                self.assertIn("semi-amplitude relativa ≤5%", status)
                self.assertIn("não 30 jobs", status)
                self.assertIn("Plano 10×11 supersedido", status)
                self.assertIn("campanha formal não aprovada", status)
                note = ET.fromstring(archive.read("ppt/notesSlides/notesSlide12.xml"))
                note_text = " ".join(node.text or "" for node in note.findall(f".//{{{A}}}t"))
                self.assertIn("N=30 são 30 repetições de cada condição dentro de um job", note_text)
                self.assertIn("110 jobs", note_text)
                limits = " ".join(shape_texts(archive, slides[6]))
                self.assertIn("não a coleta nem todo o estudo", limits)
                notes = ET.fromstring(archive.read("ppt/notesSlides/notesSlide5.xml"))
                note_text = " ".join(node.text or "" for node in notes.findall(f".//{{{A}}}t"))
                self.assertIn("não repete o estudo independentemente", note_text)
                chart_text = " ".join(shape_texts(archive, slides[4]))
                self.assertIn("sem intervalos de confiança", chart_text)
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
