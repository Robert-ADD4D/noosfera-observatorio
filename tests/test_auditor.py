import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "auditor", BASE / "agents/3_auditor_epistemico.py"
)
auditor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(auditor)

EDICION_PATH = BASE / "public/data/edicion_00.json"
ESQUEMA_PATH = BASE / "schemas/edition.schema.json"


class TestAuditorEpistemicoV031(unittest.TestCase):
    def setUp(self):
        self.edicion = json.loads(EDICION_PATH.read_text(encoding="utf-8"))

    def _run_with_modified(self, data: dict) -> int:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "edicion.json"
            p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            return auditor.auditar(p, ESQUEMA_PATH, check_urls=False)

    def test_edicion_actual_valida_formato(self):
        self.assertEqual(auditor.auditar(EDICION_PATH, ESQUEMA_PATH, check_urls=False), 0)

    def test_rechaza_consenso_con_una_sola_fuente(self):
        bad = copy.deepcopy(self.edicion)
        bad["capas"]["tribuna_abierta"][0]["afirmaciones"][0]["sources"] = [
            {"fuente_id": "butlin2025", "url": "https://pubmed.ncbi.nlm.nih.gov/41219038/", "relation": "apoya"}
        ]
        self.assertEqual(self._run_with_modified(bad), 1)

    def test_rechaza_hipotesis_sin_fuente_critica(self):
        bad = copy.deepcopy(self.edicion)
        bad["capas"]["analisis_vanguardia"][0]["afirmaciones"][0]["sources"] = [
            {"fuente_id": "tononi2016", "url": "https://pubmed.ncbi.nlm.nih.gov/27225071/", "relation": "apoya"}
        ]
        self.assertEqual(self._run_with_modified(bad), 1)

    def test_rechaza_url_divergente(self):
        bad = copy.deepcopy(self.edicion)
        bad["capas"]["tribuna_abierta"][0]["afirmaciones"][1]["sources"][0]["url"] = "https://example.org/falsa"
        self.assertEqual(self._run_with_modified(bad), 1)

    def test_rechaza_especulacion_con_confianza_alta(self):
        bad = copy.deepcopy(self.edicion)
        bad["capas"]["analisis_vanguardia"][1]["afirmaciones"][1]["confidence"] = "alta"
        self.assertEqual(self._run_with_modified(bad), 1)

    def test_rechaza_verificado_sin_revisor_o_localizacion(self):
        bad = copy.deepcopy(self.edicion)
        bad["capas"]["tribuna_abierta"][0]["afirmaciones"][1]["verificacion_humana"]["verificado"] = True
        self.assertEqual(self._run_with_modified(bad), 1)

    def test_rechaza_estado_publicable_sin_todas_firmadas(self):
        bad = copy.deepcopy(self.edicion)
        bad["estado"] = "verificado_publicable"
        self.assertEqual(self._run_with_modified(bad), 1)


if __name__ == "__main__":
    unittest.main()
