import unittest
import os
import json
from bible_voice_app import BibleParser, BibleAppBackend

class TestBibleParser(unittest.TestCase):
    def setUp(self):
        self.parser = BibleParser()

    def test_simple_reference(self):
        result = self.parser.parse_reference("John 3 16")
        self.assertIsNotNone(result)
        self.assertEqual(result['filename'], "John.json")
        self.assertEqual(result['chapter'], 3)
        self.assertEqual(result['verse'], 16)

    def test_chapter_verse_keyword(self):
        result = self.parser.parse_reference("Genesis chapter 1 verse 1")
        self.assertIsNotNone(result)
        self.assertEqual(result['filename'], "Genesis.json")
        self.assertEqual(result['chapter'], 1)
        self.assertEqual(result['verse'], 1)

    def test_colon_reference(self):
        result = self.parser.parse_reference("revelation 22:21")
        self.assertIsNotNone(result)
        self.assertEqual(result['filename'], "Revelation.json")
        self.assertEqual(result['chapter'], 22)
        self.assertEqual(result['verse'], 21)

    def test_numbered_book(self):
        result = self.parser.parse_reference("1 John 1 1")
        self.assertIsNotNone(result)
        self.assertEqual(result['filename'], "1John.json")
        self.assertEqual(result['chapter'], 1)
        self.assertEqual(result['verse'], 1)

    def test_book_alias(self):
        result = self.parser.parse_reference("psalm 23 1")
        self.assertIsNotNone(result)
        self.assertEqual(result['filename'], "Psalms.json")
        self.assertEqual(result['chapter'], 23)
        self.assertEqual(result['verse'], 1)

    def test_invalid_reference(self):
        result = self.parser.parse_reference("Not a book 1 1")
        self.assertIsNone(result)

class TestBibleAppBackend(unittest.TestCase):
    def setUp(self):
        self.backend = BibleAppBackend()

    def test_get_verse_success(self):
        result = self.backend.get_verse("John 3 16")
        self.assertNotIn("error", result)
        self.assertEqual(result['book'], "John")
        self.assertEqual(result['chapter'], "3")
        self.assertEqual(result['verse'], "16")
        self.assertIn("For God so loved the world", result['text'])

    def test_get_verse_invalid_book(self):
        result = self.backend.get_verse("FakeBook 1 1")
        self.assertIn("error", result)
        self.assertEqual(result["error"], "Could not parse the reference.")


    def test_get_verse_invalid_chapter(self):
        result = self.backend.get_verse("John 50 1")
        self.assertIn("error", result)
        self.assertEqual(result["error"], "Chapter 50 not found in John.")

    def test_get_verse_invalid_verse(self):
        result = self.backend.get_verse("John 1 100")
        self.assertIn("error", result)
        self.assertEqual(result["error"], "Verse 100 not found in Chapter 1 of John.")

if __name__ == '__main__':
    unittest.main()
