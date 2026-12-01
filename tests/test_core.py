import unittest

from tiny_string_width import char_width, string_width, strip_invisible


class CharWidthTests(unittest.TestCase):
    def test_ascii_letter_is_one(self):
        self.assertEqual(char_width("a"), 1)

    def test_digit_is_one(self):
        self.assertEqual(char_width("7"), 1)

    def test_space_is_one(self):
        self.assertEqual(char_width(" "), 1)

    def test_cjk_ideograph_is_two(self):
        self.assertEqual(char_width("\u4e2d"), 2)

    def test_hiragana_is_two(self):
        self.assertEqual(char_width("\u3042"), 2)

    def test_fullwidth_latin_is_two(self):
        self.assertEqual(char_width("\uff21"), 2)

    def test_combining_accent_is_zero(self):
        self.assertEqual(char_width("\u0301"), 0)

    def test_zero_width_space_is_zero(self):
        self.assertEqual(char_width("\u200b"), 0)

    def test_control_character_is_zero(self):
        self.assertEqual(char_width("\x00"), 0)

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            char_width(65)

    def test_rejects_empty_string(self):
        with self.assertRaises(ValueError):
            char_width("")

    def test_rejects_multi_character_string(self):
        with self.assertRaises(ValueError):
            char_width("ab")


class StringWidthTests(unittest.TestCase):
    def test_empty_string_is_zero(self):
        self.assertEqual(string_width(""), 0)

    def test_pure_ascii(self):
        self.assertEqual(string_width("hello"), 5)

    def test_mixed_ascii_and_cjk(self):
        self.assertEqual(string_width("a\u4e2db"), 4)

    def test_two_cjk_characters(self):
        self.assertEqual(string_width("\u4e2d\u6587"), 4)

    def test_combining_mark_adds_nothing(self):
        # "e" plus a combining acute accent renders as one column.
        self.assertEqual(string_width("e\u0301"), 1)

    def test_zero_width_space_adds_nothing(self):
        self.assertEqual(string_width("a\u200bb"), 2)

    def test_emoji_is_two(self):
        self.assertEqual(string_width("\U0001f600"), 2)

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            string_width(None)


class StripInvisibleTests(unittest.TestCase):
    def test_removes_combining_mark(self):
        self.assertEqual(strip_invisible("e\u0301"), "e")

    def test_removes_zero_width_space(self):
        self.assertEqual(strip_invisible("a\u200bb"), "ab")

    def test_keeps_visible_characters(self):
        self.assertEqual(strip_invisible("a\u4e2db"), "a\u4e2db")

    def test_empty_string(self):
        self.assertEqual(strip_invisible(""), "")

    def test_only_invisible_becomes_empty(self):
        self.assertEqual(strip_invisible("\u200b\u0301"), "")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            strip_invisible(b"bytes")


if __name__ == "__main__":
    unittest.main()
