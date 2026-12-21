import unittest
from osv_audit import parse_requirements, to_sarif


class TestOsvAudit(unittest.TestCase):
    def test_parse_requirements(self):
        text = "requests==2.19.0\n# comment\nflask>=2.0\nurllib3==1.24.1 ; python_version >= '3.8'\n"
        pkgs = parse_requirements(text)
        self.assertEqual(len(pkgs), 2)
        self.assertEqual(pkgs[0], {"ecosystem": "PyPI", "name": "requests", "version": "2.19.0"})
        self.assertEqual(pkgs[1], {"ecosystem": "PyPI", "name": "urllib3", "version": "1.24.1"})

    def test_to_sarif(self):
        pkgs = [{"ecosystem": "PyPI", "name": "requests", "version": "2.19.0"}]
        osv_resp = {"results": [{"vulns": [{"id": "GHSA-x84v-xcm2-53pg"}]}]}
        sarif = to_sarif(pkgs, osv_resp, "requirements.txt")
        self.assertEqual(sarif["version"], "2.1.0")
        self.assertEqual(len(sarif["runs"][0]["results"]), 1)
        self.assertEqual(sarif["runs"][0]["results"][0]["ruleId"], "GHSA-x84v-xcm2-53pg")


if __name__ == "__main__":
    unittest.main()
