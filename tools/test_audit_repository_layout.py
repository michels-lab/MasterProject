"""Synthetic tests for the migration audit; no OpenFOAM or checkout edits."""
import unittest
from collections import Counter
from audit_repository_layout import moved, with_dirs, missing_links, normalized_protected

class LayoutAuditTests(unittest.TestCase):
    def test_exact_prefixes(self):
        self.assertEqual(moved("cases_3d/A/README.md"), "Sources/cases_3d/A/README.md")
        self.assertEqual(moved("analysis_tools/read.py"), "Analysis/analysis_tools/read.py")
        self.assertEqual(moved("backups/a"), "Archive/backups/a")
        self.assertEqual(moved("docs/cases_3d/a"), "docs/cases_3d/a")
    def test_old_valid_link_becomes_regression(self):
        old = with_dirs({"README.md", "cases_3d/A/README.md"})
        new = with_dirs({"README.md", "Sources/cases_3d/A/README.md"})
        text = "[A](cases_3d/A/README.md)"
        self.assertEqual(missing_links("README.md", text, old), Counter())
        self.assertEqual(missing_links("README.md", text, new), Counter({"cases_3d/A/README.md": 1}))
        self.assertEqual(missing_links("README.md", "[A](Sources/cases_3d/A/README.md)", new), Counter())
    def test_relative_link_and_directory(self):
        entries = with_dirs({"Sources/cases_3d/A/README.md", "docs/guide.md"})
        self.assertEqual(missing_links("Sources/cases_3d/A/README.md",
                         "[guide](../../../docs/guide.md#title) [folder](../../../docs)", entries), Counter())
    def test_ignores_external_and_code(self):
        self.assertEqual(missing_links("README.md",
                         "[external](https://example.com/a) [anchor](#a)\n~~~sh\n[x](not-real)\n~~~", set()), Counter())
    def test_preserves_scientific_numeric_changes(self):
        a = "1500,analysis_results/a.csv"
        b = "1500,Analysis/analysis_results/a.csv"
        c = "1501,Analysis/analysis_results/a.csv"
        self.assertEqual(normalized_protected(a), normalized_protected(b))
        self.assertNotEqual(normalized_protected(a), normalized_protected(c))

if __name__ == "__main__":
    unittest.main()
