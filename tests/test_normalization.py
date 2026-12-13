import unittest
from fractions import Fraction

from pharmasearch import form_code, normalize, parse_query, parse_strength


class NormalizationTests(unittest.TestCase):
    def test_accent_and_spacing(self):
        self.assertEqual(normalize("  Œuvre  ÉTÉ\u00a0CP "), "oeuvre ete cp")
        self.assertEqual(normalize("Été"), normalize("E\u0301te\u0301"))

    def test_quantities(self):
        self.assertEqual(parse_strength("0,025 g"), parse_strength("25 MG"))
        self.assertEqual(parse_strength("25 μg").value, Fraction(1, 40))
        self.assertEqual(parse_strength("25 µg"), parse_strength("0.025 mg"))
        self.assertEqual(parse_strength("0.025mg"), parse_strength("25mcg"))
        self.assertNotEqual(parse_strength("25 mg"), parse_strength("25 µg"))

    def test_activity(self):
        self.assertEqual(parse_strength("2 UI/mL"), parse_strength("10 IU/5 ml"))
        self.assertNotEqual(parse_strength("10 IU"), parse_strength("10 mg"))

    def test_concentration(self):
        self.assertEqual(parse_strength("50mg/5 ml"), parse_strength("10 g/l"))
        self.assertNotEqual(parse_strength("10mg/ml"), parse_strength("10 mg"))
        self.assertNotEqual(parse_strength("1mg/ml"), parse_strength("1 mg/l"))

    def test_percent(self):
        self.assertEqual(parse_strength("1% m/v"), parse_strength("1 % w/v"))
        self.assertNotEqual(parse_strength("1% m/v"), parse_strength("1 % m/m"))
        self.assertNotEqual(parse_strength("1% v/v"), parse_strength("1% w/v"))

    def test_malformed_quantities(self):
        for text in (
            "1%",
            "1,000mg",
            "1.000 g",
            "0mg",
            "-25mg",
            "1..5g",
            ".5g",
            "1e5g",
            "5mg/0ml",
            "03 mg",
            "5/2mg",
            "1 g + 1",
            "1 mL",
            "2 g/kg",
            "1²mg",
            "1\u03012mg",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_strength(text)

    def test_forms(self):
        self.assertEqual(form_code("gélules"), form_code("cápsula"))
        self.assertEqual(form_code("tablet xr"), form_code("cp lp"))
        self.assertNotEqual(form_code("comprimé"), form_code("cp lp"))
        self.assertNotEqual(form_code("gel"), form_code("gélule"))
        self.assertNotEqual(form_code("syrup"), form_code("suspension buvable"))
        with self.assertRaises(ValueError):
            form_code("aerosol")

    def test_phrases(self):
        for text in (
            "Je cherche Zéfalyne 25mg cp à dispo",
            "Where can I find Zefalyne 25 mg tablets?",
            "Bonjour, avez-vous Zefalyne25mg cp svp ?",
            "Busco Zefalyne 25 mg comprimido",
        ):
            with self.subTest(text=text):
                parsed = parse_query(text)
                self.assertTrue(parsed.sentence)
                self.assertEqual(parsed.form, "tablet")
                self.assertEqual(parsed.terms[0].name, "zefalyne")
                self.assertEqual(parsed.terms[0].strength, parse_strength("25mg"))

    def test_reject_uncertain_input(self):
        for text in (
            "",
            " ",
            "ab",
            None,
            "x" * 257,
            "foo\nbar",
            "ab\u200bcd",
            "a\x00b",
            "not Zefalyne",
            "noravelle + noravelle",
            "abc + def + ghi + jkl + mno",
            "abc 1mg + 2mg cp",
            "abc 25",
            "abc 10 or 20 mg",
            "abc 25mg cp sirop",
            "abc 25mg x 20 cp",
            "#a25 25mg",
            "#á25",
            "abc 3mg/5mg cp",
            "abc ou def",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_query(text)

    def test_compressed_label(self):
        self.assertEqual(parse_query("Zefalyne25mgcp"), parse_query("Zefalyne 25 mg cp."))
        self.assertEqual(parse_query("Zefalyne25mgcp").form, "tablet")
        with self.assertRaises(ValueError):
            parse_query("Zefalyne25mgcp50")

    def test_bound_components(self):
        query = parse_query("Alpha 5 mg + Bêta 10 mg gélule")
        self.assertEqual(query.form, "capsule")
        self.assertEqual(
            [(term.name, term.strength.value) for term in query.terms],
            [("alpha", 5), ("beta", 10)],
        )
