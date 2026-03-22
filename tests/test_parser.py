import unittest
from pathlib import Path
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
import parser

class TestParser(unittest.TestCase):
    def setUp(self):
        # Przykładowy plik HTML z workspace
        self.html_path = Path("/home/vaari/.htmls/11-01.10.2025.html")
        if self.html_path.exists():
            self.html_content = self.html_path.read_text(encoding="utf-8")
        else:
            self.html_content = ""

    def test_parser_returns_sections(self):
        result = parser.parsuj_dane_medyczne(self.html_content)
        self.assertIn('sekcje_tekstowe', result)
        self.assertIsInstance(result['sekcje_tekstowe'], dict)

    def test_parser_returns_wyniki_do_analizy(self):
        result = parser.parsuj_dane_medyczne(self.html_content)
        self.assertIn('wyniki_do_analizy', result)
        self.assertIsInstance(result['wyniki_do_analizy'], list)

    def test_parser_extracts_parameters(self):
        result = parser.parsuj_dane_medyczne(self.html_content)
        # Sprawdź, czy parser wyciąga jakiekolwiek parametry
        self.assertTrue(any('parametr' in w for w in result['wyniki_do_analizy']))

if __name__ == "__main__":
    unittest.main()
