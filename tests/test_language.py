"""Проверки синтаксиса, вложенности и объявлений констант."""

import unittest

from src.configlang.language import ConfigurationError, translate


class LanguageTest(unittest.TestCase):
    """Проверки конструкций учебного языка."""

    def test_positive_number(self):
        self.assertEqual(translate("123"), 123)

    def test_comments(self):
        text = "-- заголовок\n{a: 1, -- внутри\n b: 2} -- конец"
        self.assertEqual(translate(text), {"a": 1, "b": 2})

    def test_empty_collections(self):
        self.assertEqual(translate("<< {}, << >> >>"), [{}, []])

    def test_nested_collections_and_names(self):
        text = "{_a1: << {B2: <<1, 2>>}, <<3>> >>}"
        self.assertEqual(translate(text), {"_a1": [{"B2": [1, 2]}, [3]]})

    def test_constants_of_all_types(self):
        text = "N: 7\nxs: <<#(N)>>\nd: {v: #(xs)}\n<<#(N), #(xs), #(d)>>"
        self.assertEqual(translate(text), [7, [7], {"v": [7]}])

    def test_reference_as_root(self):
        self.assertEqual(translate("N: 4\n#(N)"), 4)

    def test_each_document_has_its_own_constants(self):
        translate("N: 4\n#(N)")
        with self.assertRaisesRegex(ConfigurationError, "неизвестная"):
            translate("#(N)")

    def test_invalid_numbers(self):
        for text in ("0", "01", "-1", "+1", "1.5", "1e3"):
            with self.subTest(text=text):
                with self.assertRaises(ConfigurationError):
                    translate(text)

    def test_invalid_syntax(self):
        cases = (
            "", "<<1 2>>", "<<1,>>", "{a: 1", "{a: 1,}", "{2name: 1}",
            "{ключ: 1}", "#(2x)", "#(x", "x: 1", "1 2", "x: 1y: 2 {}",
        )
        for text in cases:
            with self.subTest(text=text):
                with self.assertRaises(ConfigurationError):
                    translate(text)

    def test_error_position(self):
        with self.assertRaises(ConfigurationError) as caught:
            translate("{\n a: 0\n}")
        self.assertEqual((caught.exception.line, caught.exception.column),
                         (2, 5))

    def test_end_of_file_position(self):
        with self.assertRaises(ConfigurationError) as caught:
            translate("<<1,\n")
        self.assertEqual((caught.exception.line, caught.exception.column),
                         (2, 1))

    def test_invalid_constant_and_dictionary(self):
        cases = (
            ("x: #(y)\ny: 3\n#(x)", "неизвестная"),
            ("x: 1\nx: 2\n#(x)", "уже объявлена"),
            ("{a: 1, a: 2}", "задано повторно"),
        )
        for text, message in cases:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigurationError, message):
                    translate(text)
