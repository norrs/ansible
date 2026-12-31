from pathlib import Path
import re
import unittest

from jinja2 import Environment, StrictUndefined
import yaml


class ComposeImageTests(unittest.TestCase):
    def setUp(self):
        tasks = yaml.safe_load((Path(__file__).parent / 'tasks/compose-images.yaml').read_text())
        self.task = next(t['ansible.builtin.replace'] for t in tasks if 'ansible.builtin.replace' in t)
        self.env = Environment(undefined=StrictUndefined)
        self.env.filters['regex_escape'] = re.escape

    def replace(self, source, service='app'):
        values = {'item': {'key': service, 'value': 'localhost/app:runtime-v1'}}
        pattern = self.env.from_string(self.task['regexp']).render(**values)
        replacement = self.env.from_string(self.task['replace']).render(**values)
        return re.sub(pattern, replacement, source)

    def test_preserves_quotes_secrets_and_other_services(self):
        for quote in ('', '"', "'"):
            source = f'''services:
  app:
    container_name: app
    image: {quote}vendor/app:old{quote}
    environment:
      PASSWORD: synthetic-secret-with-colons:123
      IMAGE_DESCRIPTION: vendor/app:old
  app-worker:
    image: vendor/app:old
  database:
    image: postgres:15
'''
            result = self.replace(source)
            self.assertEqual(result, source.replace(f'image: {quote}vendor/app:old{quote}', f'image: {quote}localhost/app:runtime-v1{quote}', 1))
            self.assertEqual(self.replace(result), result)

    def test_missing_image_cannot_replace_a_neighbour(self):
        source = 'services:\n  app:\n    command: run\n  database:\n    image: postgres:15\n'
        self.assertEqual(self.replace(source), source)

    def test_service_name_is_literal(self):
        source = 'services:\n  app-v1:\n    image: old:a\n  app.v1:\n    image: old:b\n'
        self.assertEqual(self.replace(source, 'app.v1'), source.replace('old:b', 'localhost/app:runtime-v1'))


if __name__ == '__main__':
    unittest.main()
