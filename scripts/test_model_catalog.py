import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

catalog = runpy.run_path(str(Path(__file__).with_name("update-model-catalog.py")))


class GeminiCatalogTest(unittest.TestCase):
    def test_unmatched_index_rejects_refresh(self):
        pages = ["## All Gemini 4 models\n[Neon](/docs/models/gemini-4-neon)", """{% table %}
* Model
* Default thinking
* Levels supported
---
* gemini-4-carbon
* On
* high
{% /table %}"""]
        refresh = catalog["refresh_source"]
        with patch.dict(refresh.__globals__, fetch=lambda url: pages.pop(0)):
            with self.assertRaisesRegex(ValueError, "No listed Gemini models"):
                refresh("gemini")

    def test_html_tables_and_multiline_limits(self):
        docs = "https://aistudio.google.com/docs/"
        pages = {
            docs + "models.md": """## All Gemini 4 models
[Carbon](/docs/models/gemini-4-carbon)
[Lite](/docs/models/gemini-2.5-flash-lite)""",
            catalog["SOURCES"]["gemini"][0]: """
<table><thead><tr><th>Model</th><th>Default thinking</th><th>Levels supported</th></tr></thead>
<tbody><tr><th>gemini-4-carbon</th><th>On (medium)</th><th>low, medium, high</th></tr>
<tr><td>gemini-4-argon</td><td>On</td><td>high</td></tr></tbody></table>
<table><tr><th>**2.5 Flash Lite**</th><th>Model does not think</th><th>`512` to `24576`</th>
<th>`thinkingBudget = 0`</th><th>`thinkingBudget = -1`</th></tr></table>""",
            docs + "deprecations.md": """<table><tr><th>`gemini-2.5-flash-lite`</th>
<th>July 2025</th><th>No shutdown date announced</th><th></th></tr></table>""",
            docs + "models/gemini-4-carbon.md": """**Output**
Text
**Context window (unified input and output token limit)**
1,048,576
**Max output**
65,536 (default)
""",
            docs + "models/gemini-2.5-flash-lite.md": "**Outputs** Text\n**Output token limit** 8,192",
        }
        refresh = catalog["refresh_source"]
        with patch.dict(refresh.__globals__, fetch=pages.__getitem__):
            lite, carbon = refresh("gemini")
        self.assertEqual(lite["thinkingBudget"], {"min": 512, "max": 24576, "off": 0, "dynamic": -1})
        self.assertEqual(carbon["thinkingLevels"], ["low", "medium", "high"])
        self.assertEqual(carbon["contextLength"], 1048576)
        self.assertEqual(carbon["maxOutputTokens"], 65536)


if __name__ == "__main__":
    unittest.main()
