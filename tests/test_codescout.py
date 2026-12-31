import unittest
import os
import sys

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from codescout import build_index, search_index, find_duplicates, similarity_ratio

class TestCodeScout(unittest.TestCase):
    def setUp(self):
        self.fixtures_dir = os.path.join(os.path.dirname(__file__), '..', 'fixtures')
        self.index = build_index(self.fixtures_dir)

    def test_indexes_fixtures_correctly(self):
        self.assertTrue(len(self.index) >= 5, f"Expected at least 5 functions indexed, got {len(self.index)}")
        names = [item['name'] for item in self.index]
        self.assertIn('formatCurrency', names)
        self.assertIn('formatRelativeDate', names)
        self.assertIn('slugifyString', names)
        self.assertIn('formatMoney', names)

    def test_similarity_search_matches_query(self):
        # Searching for 'formatDate' should match 'formatRelativeDate' with high score
        matches = search_index(self.index, 'formatDate')
        self.assertTrue(len(matches) > 0)
        top_match_item = matches[0][1]
        self.assertEqual(top_match_item['name'], 'formatRelativeDate')

    def test_empty_queries_do_not_match_every_declaration(self):
        self.assertEqual(search_index(self.index, ''), [])
        self.assertEqual(search_index(self.index, '   '), [])

    def test_similarity_ratio_normalization(self):
        # snake_case and camelCase should match strongly
        score = similarity_ratio('format_date', 'formatDate')
        self.assertGreaterEqual(score, 0.9)

    def test_duplication_audit_detects_duplicate_names(self):
        dupes = find_duplicates(self.index)
        # 'formatRelativeDate' is defined in both existing_utils.ts and reinvented_code.ts
        self.assertIn('formatRelativeDate', dupes)
        self.assertEqual(len(dupes['formatRelativeDate']), 2)

    def test_tokenized_word_matching(self):
        from codescout import tokenize_words
        words = tokenize_words('calculateTotalDiscount')
        self.assertEqual(words, {'calculate', 'total', 'discount'})
        
        # Multi-word query 'format date' should match formatRelativeDate
        matches = search_index(self.index, 'format date')
        self.assertTrue(len(matches) > 0)
        self.assertEqual(matches[0][1]['name'], 'formatRelativeDate')

    def test_generate_import_snippet(self):
        from codescout import generate_import_snippet
        ts_item = {'name': 'formatCurrency', 'file': 'src/utils/format.ts'}
        self.assertEqual(generate_import_snippet(ts_item), "import { formatCurrency } from './src/utils/format';")

        py_item = {'name': 'calculate_tax', 'file': 'core/billing.py'}
        self.assertEqual(generate_import_snippet(py_item), "from core.billing import calculate_tax")

        dart_item = {'name': 'formatDate', 'file': 'lib/utils/date_formatter.dart'}
        self.assertEqual(generate_import_snippet(dart_item), "import 'lib/utils/date_formatter.dart';")

    def test_hook_installation_preserves_existing_hook(self):
        import tempfile
        from pathlib import Path
        from codescout import install_git_hook
        with tempfile.TemporaryDirectory() as directory:
            hooks = Path(directory) / '.git' / 'hooks'
            hooks.mkdir(parents=True)
            self.assertTrue(install_git_hook(directory))
            hook = hooks / 'pre-commit'
            original = hook.read_text()
            self.assertIn(os.path.abspath(__import__('codescout').__file__), original)
            self.assertFalse(install_git_hook(directory))
            self.assertEqual(hook.read_text(), original)

    def test_indexes_python_functions_with_return_annotations(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'helpers.py'
            source.write_text('def parse_value(value: str) -> int:\n    return int(value)\n')
            matches = search_index(build_index(directory), 'parse_value')
            self.assertEqual(matches[0][1]['name'], 'parse_value')

    def test_python_examples_inside_docstrings_and_comments_are_not_indexed(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'helpers.py'
            source.write_text('"""\ndef imaginary():\n    pass\n"""\n'
                              '# def commented():\n'
                              'example = "function not_python() {}"\n'
                              'def actual(value: str) -> str:\n    return value\n'
                              'async def load():\n    return None\n')
            names = [item['name'] for item in build_index(directory)]
            self.assertEqual(names, ['actual', 'load'])

    def test_missing_target_does_not_pass(self):
        import subprocess
        script = os.path.abspath(__import__('codescout').__file__)
        result = subprocess.run([sys.executable, script, '--audit', '--dir', '/missing-target-xyz'],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('directory does not exist', result.stderr)

    def test_unreadable_source_does_not_produce_a_clean_audit(self):
        import subprocess
        import tempfile
        from pathlib import Path
        script = os.path.abspath(__import__('codescout').__file__)
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / 'broken.py').write_bytes(b'\xff')
            result = subprocess.run([sys.executable, script, '--audit', '--dir', directory],
                                    capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('Cannot index', result.stderr)

    def test_does_not_index_declarations_inside_block_comments(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'helpers.ts'
            source.write_text('/*\nfunction imaginary() {}\n*/\n'
                              '/* comment */ function actual() {}\n')
            names = [item['name'] for item in build_index(directory)]
            self.assertEqual(names, ['actual'])

    def test_indexes_arrow_functions_with_unparenthesized_parameters(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'helpers.js'
            source.write_text('const twice = value => value * 2;\n'
                              'export const fetchOne = async item => item;\n')
            signatures = {item['signature'] for item in build_index(directory)}
            self.assertEqual(signatures, {'twice(value)', 'fetchOne(item)'})

    def test_indexes_common_javascript_module_extensions(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / 'one.mjs').write_text('function one() {}\n')
            (Path(directory) / 'two.cjs').write_text('function two() {}\n')
            self.assertEqual({item['name'] for item in build_index(directory)}, {'one', 'two'})

    def test_index_order_is_stable_for_duplicate_names(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'z.py').write_text('def duplicate():\n    pass\n')
            (root / 'a.py').write_text('def duplicate():\n    pass\n')
            duplicates = find_duplicates(build_index(directory))['duplicate']
            self.assertEqual([Path(item['file']).name for item in duplicates], ['a.py', 'z.py'])

    def test_virtual_environment_functions_are_not_indexed_as_project_code(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'project.py').write_text('def actual():\n    pass\n')
            for name in ('.venv', 'venv', '.tox'):
                folder = root / name
                folder.mkdir()
                (folder / 'dependency.py').write_text('def not_project_code():\n    pass\n')
            self.assertEqual([item['name'] for item in build_index(directory)], ['actual'])

if __name__ == '__main__':
    unittest.main()
