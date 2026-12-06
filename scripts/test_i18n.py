"""Check translation coverage and keep both submission forms equivalent."""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHINESE = re.compile(r'[\u3400-\u9fff]')
source = (ROOT / 'assets/translations.js').read_text()
TRANSLATIONS = json.loads(source.split('=', 1)[1].rstrip(';\n'))
DOC_TRANSLATIONS = json.loads((ROOT / 'assets/docs-translations.js').read_text().split('=', 1)[1].rstrip(';\n'))
TRANSLATIONS.update(DOC_TRANSLATIONS)


class InterfaceText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'noscript'):
            self.skip += 1
        if not self.skip:
            self.text.extend(value for key, value in attrs if key in ('aria-label', 'placeholder', 'content') and value)

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript'):
            self.skip -= 1

    def handle_data(self, text):
        if not self.skip:
            self.text.append(text.strip())


class TranslationTests(unittest.TestCase):
    def assert_translated(self, text):
        if CHINESE.search(text):
            self.assertTrue(text in TRANSLATIONS, f'Missing translation: {text}')
            self.assertFalse(CHINESE.search(TRANSLATIONS[text]), text)

    def test_public_pages(self):
        for name in ('index.html', 'submit.html', 'docs/audit.html', 'docs/macd-comparison.html', 'docs/index.html', 'media.html'):
            with self.subTest(page=name):
                content = (ROOT / name).read_text()
                parser = InterfaceText()
                parser.feed(content)
                for text in parser.text:
                    if text not in ('中文', '语言 / Language'):
                        self.assert_translated(text)
                self.assertIn('data-language', content)
                self.assertIn('assets/i18n.js', content)

    def test_catalog(self):
        for item in json.loads((ROOT / 'catalog.json').read_text())['items']:
            with self.subTest(configuration=item['id']):
                for key in ('name', 'description', 'note', 'statusText', 'source'):
                    self.assert_translated(item[key])
                for coverage in item.get('validation', {}).get('coverage', []):
                    self.assert_translated(coverage)
                self.assert_translated(item.get('referenceComparison', {}).get('reference', ''))

    def test_submission_forms(self):
        forms = [json.loads((ROOT / '.github/ISSUE_TEMPLATE' / name).read_text()) for name in ('config-submission.yml', 'config-submission-en.yml')]
        self.assertEqual(forms[0]['labels'], forms[1]['labels'])
        self.assertEqual(forms[0]['assignees'], forms[1]['assignees'])
        self.assertEqual([(row.get('id'), row['type'], row.get('validations')) for row in forms[0]['body']], [(row.get('id'), row['type'], row.get('validations')) for row in forms[1]['body']])
        self.assertFalse(CHINESE.search(json.dumps(forms[1], ensure_ascii=False)))


if __name__ == '__main__':
    unittest.main()
