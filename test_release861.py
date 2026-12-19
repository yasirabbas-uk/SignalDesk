import argparse
import unittest
import attio_write_test as pilot
from pathlib import Path


class ReleaseChecks(unittest.TestCase):
    def test_normalise_test_domain(self):
        self.assertEqual(pilot.parse_domain(' Demo.Example '), 'demo.example')

    def test_reject_ambiguous_targets(self):
        for value in ('', 'https://demo.example', 'demo.example/', 'test@demo.example',
                      'demo.example:443', '*.example', 'demo..example', '-demo.example',
                      'a' * 64 + '.example', 'demo.example\\nother.example'):
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                pilot.parse_domain(value)

    def test_release_labels(self):
        root = Path(__file__).resolve().parent
        for name in ('docs/inbox.html', 'docs/priority.html', 'README.md', 'START-HERE.txt'):
            with self.subTest(name=name):
                self.assertIn('8.6.1', (root / name).read_text(encoding='utf-8'))
