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

if __name__ == '__main__':
    unittest.main()
