import base64
import io
import unittest
import zipfile
from custom_components.ha_heating_manager.analysis_package import make_package,csv_text

class AnalysisPackageTests(unittest.TestCase):
    def data(self):
        return {"period":{"start":"2026-01-01T00:00:00+00:00","end":"2026-01-02T00:00:00+00:00"},"timezone":"Europe/Berlin","configuration_at_export":{"rooms":[{"id":"a","name":"<script>alert(1)</script>"}],"rules":[]},"current_decisions":{"rooms":{}},"sources":{},"limitations":[],"journal":[]}
    def archive(self,profile):
        return zipfile.ZipFile(io.BytesIO(base64.b64decode(make_package(self.data(),profile))))
    def test_full(self):
        with self.archive("full") as z:
            self.assertIsNone(z.testzip())
            self.assertIn("Für KI/Konfiguration.json",z.namelist())
            self.assertIn("BITTE ZUERST LESEN.txt",z.namelist())
            report=z.read("Für Menschen/Analysebericht.html").decode()
            self.assertNotIn("<script>",report)
            self.assertIn("&lt;script&gt;",report)
    def test_profiles(self):
        for profile,excluded in [("human","Für KI/"),("ai","Für Menschen/")]:
            with self.archive(profile) as z:
                self.assertFalse(any(n.startswith(excluded) for n in z.namelist()))
    def test_csv_formula(self):
        self.assertIn("'=1+1",csv_text(["a"],[["=1+1"]]))
