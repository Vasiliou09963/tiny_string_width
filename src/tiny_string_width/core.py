"""Terminal column width calculation for monospace text.

The width rules implemented here are a deliberate simplification of the
East Asian Width property and the Unicode combining-character tables.
We classify codepoints into three buckets: zero-width (combining marks,
zero-width space/joiner, control characters), wide (East Asian Wide and
Fullwidth ranges), and narrow (everything else).  This is enough to lay
out terminal output correctly without shipping the full Unicode tables.
"""

__all__ = ["char_width", "string_width", "strip_invisible"]


# Codepoints that occupy no terminal column.  This includes the combining
# diacritical marks, the zero-width formatting characters, and the C0/C1
# control ranges (which terminals do not advance past).
_ZERO_WIDTH_RANGES = (
    (0x0000, 0x001F),  # C0 controls
    (0x007F, 0x009F),  # DEL and C1 controls
    (0x0300, 0x036F),  # combining diacritical marks
    (0x0483, 0x0489),  # Cyrillic combining marks
    (0x0591, 0x05BD),  # Hebrew accents
    (0x0610, 0x061A),  # Arabic marks
    (0x064B, 0x065F),  # Arabic combining marks
    (0x0670, 0x0670),  # Arabic letter superscript alef
    (0x06D6, 0x06DC),  # Arabic small high marks
    (0x0E31, 0x0E31),  # Thai vowel sign
    (0x0E34, 0x0E3A),  # Thai combining marks
    (0x0EB1, 0x0EB1),  # Lao vowel sign
    (0x0EB4, 0x0EBC),  # Lao combining marks
    (0x200B, 0x200F),  # zero-width space/joiners, bidi marks
    (0x2028, 0x202E),  # line/paragraph separators, bidi overrides
    (0x2060, 0x2064),  # word joiner and invisible operators
    (0xFE00, 0xFE0F),  # variation selectors
    (0xFE20, 0xFE2F),  # combining half marks
    (0xFEFF, 0xFEFF),  # byte order mark
)


# East Asian Wide and Fullwidth ranges.  These are the codepoints that
# render two columns wide in a monospace terminal.
_WIDE_RANGES = (
    (0x1100, 0x115F),  # Hangul Jamo initial consonants
    (0x2E80, 0x303E),  # CJK radicals, Kangxi radicals, CJK symbols
    (0x3041, 0x33FF),  # Hiragana, Katakana, Bopomofo, CJK compat
    (0x3400, 0x4DBF),  # CJK Unified Ideographs Extension A
    (0x4E00, 0x9FFF),  # CJK Unified Ideographs
    (0xA000, 0xA4CF),  # Yi Syllables and radicals
    (0xAC00, 0xD7A3),  # Hangul Syllables
    (0xF900, 0xFAFF),  # CJK Compatibility Ideographs
    (0xFE10, 0xFE19),  # vertical forms
    (0xFE30, 0xFE6F),  # CJK compatibility forms
    (0xFF00, 0xFF60),  # Fullwidth forms
    (0xFFE0, 0xFFE6),  # Fullwidth signs
    (0x1F300, 0x1F64F),  # emoji pictographs (commonly double width)
    (0x1F900, 0x1F9FF),  # supplemental emoji
    (0x20000, 0x2FFFD),  # CJK Extension B and beyond
    (0x30000, 0x3FFFD),  # CJK Extension G
)


def _in_ranges(cp, ranges):
    """Return True if codepoint *cp* falls inside any (lo, hi) range.

    A linear scan is fine: the range tables are short and this function is
    called once per character.  A binary search would add complexity without
    a measurable win for typical terminal strings.
    """
    for lo, hi in ranges:
        if lo <= cp <= hi:
            return True
    return False


def char_width(ch):
    """Return the terminal column width of a single character.

    *ch* must be a string of exactly one Unicode codepoint.  A ValueError is
    raised otherwise, because silently picking a character out of a longer
    string hides bugs at the call site.
    """
    if not isinstance(ch, str):
        raise TypeError("char_width expects a str, got %r" % type(ch).__name__)
    if len(ch) != 1:
        raise ValueError("char_width expects exactly one character, got %r" % (ch,))
    cp = ord(ch)
    if _in_ranges(cp, _ZERO_WIDTH_RANGES):
        return 0
    if _in_ranges(cp, _WIDE_RANGES):
        return 2
    return 1


def string_width(text):
    """Return the total terminal column width of *text*.

    Zero-width characters contribute nothing, wide characters contribute two
    columns, and everything else contributes one.  The result is the number of
    columns the string would occupy in a monospace terminal.
    """
    if not isinstance(text, str):
        raise TypeError("string_width expects a str, got %r" % type(text).__name__)
    total = 0
    for ch in text:
        total += char_width(ch)
    return total


def strip_invisible(text):
    """Return *text* with zero-width characters removed.

    This is useful when you want to measure or compare visible content without
    the combining marks and formatting characters that do not affect layout.
    """
    if not isinstance(text, str):
        raise TypeError("strip_invisible expects a str, got %r" % type(text).__name__)
    return "".join(ch for ch in text if char_width(ch) != 0)
