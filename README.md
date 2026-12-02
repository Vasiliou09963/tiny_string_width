# tiny_string_width

Measures the terminal column width of text in a monospace font, accounting for wide East Asian glyphs and invisible combining characters.

```python
from tiny_string_width import char_width, string_width, strip_invisible

string_width("hello")          # 5
string_width("\u4e2d\u6587")   # 4  (two wide CJK ideographs)
string_width("e\u0301")        # 1  (combining acute accent is zero width)
char_width("\u4e2d")           # 2
strip_invisible("a\u200bb")    # "ab"
```

## Why this exists

Terminals lay out text by column, not by codepoint. A string of five CJK
ideographs occupies ten columns, not five, and a string with combining accents
occupies fewer columns than it has codepoints. Getting this wrong misaligns
tables, progress bars, and box drawing.

The trade-off: this library ships a compact, hand-maintained set of ranges
instead of the full Unicode East Asian Width and combining-character tables.
That keeps it dependency-free and small, but it means a few uncommon codepoints
may be classified by the fallback rule (one column) rather than by their exact
Unicode property. The ranges cover the common CJK blocks, Hangul, fullwidth
forms, emoji, and the standard combining mark blocks.

## The awkward edge

A character that renders as zero width in one terminal may render as one column
in another. This library follows the Unicode data, which is what most modern
terminals use, but the final arbiter is the terminal itself. If you are aligning
text across terminals, leave a little slack.

## API

- `char_width(ch)` — width of a single character, `0`, `1`, or `2`. Raises
  `TypeError` for non-strings and `ValueError` unless the string is exactly one
  codepoint.
- `string_width(text)` — total column width of a string.
- `strip_invisible(text)` — the string with zero-width characters removed.

All three are exported from the package root.
