import tempfile
import unittest
from pathlib import Path
from string import Formatter
from unittest.mock import patch

import language
from artwork import matrix


class LanguageTests(unittest.TestCase):
    def test_translations_preserve_fields(self):
        def fields(message):
            return sorted(name for _, name, _, _ in Formatter().parse(message) if name)

        for source, translations in language.MESSAGES.items():
            self.assertEqual(set(translations), {"en", "es"})
            for translation in translations.values():
                with self.subTest(message=source, translation=translation):
                    self.assertTrue(translation.strip())
                    self.assertEqual(fields(source), fields(translation))

    def test_invalid_input_uses_selected_language(self):
        for code in language.LANGUAGES:
            with patch.object(language, "active", code), self.assertRaises(ValueError) as error:
                matrix("")
            with patch.object(language, "active", code):
                self.assertEqual(str(error.exception), language.tr("URLまたは文字を入力してください。"))

    def test_language_preference(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "profile" / "language.txt"
            with patch.object(language, "preference_file", return_value=path):
                self.assertEqual(language.load_preference(), "ja")
                language.remember("es")
                self.assertEqual(language.load_preference(), "es")
                path.write_text("invalid", encoding="utf-8")
                self.assertEqual(language.load_preference(), "ja")


if __name__ == "__main__":
    unittest.main()
