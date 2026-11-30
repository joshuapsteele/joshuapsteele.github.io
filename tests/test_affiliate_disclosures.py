import importlib.util
from pathlib import Path
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check-amazon-disclosures.py"
spec = importlib.util.spec_from_file_location("affiliate_disclosures", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class AffiliateDisclosureTests(unittest.TestCase):
    def test_each_affiliate_program_needs_its_own_disclosure(self):
        links = """
        <a href="https://bookshop.org/a/123/9781984861207" rel="sponsored">Bookshop</a>
        <a href="https://goto.walmart.com/c/123/456/789" rel="sponsored">Walmart</a>
        <a href="https://www.awin1.com/cread.php?awinmid=123&ued=https%3A%2F%2Flibro.fm%2Faudiobooks%2F123" rel="sponsored">Libro.fm</a>
        <a href="https://buttondown.com/example" data-affiliate-program="buttondown" rel="sponsored">Buttondown</a>
        """
        expected = [
            f"missing required {program} affiliate disclosure"
            for program in sorted(checker.PROGRAMS)
        ]
        self.assertEqual(checker.check_other_programs(links), expected)

        disclosures = "".join(
            f"<span data-affiliate-disclosure={program}>{details['statement']}</span>"
            for program, details in checker.PROGRAMS.items()
        )
        self.assertEqual(checker.check_other_programs(disclosures + links), [])

    def test_plain_retail_links_are_exempt(self):
        html = """
        <a href="https://bookshop.org/book/9781984861207">Bookshop</a>
        <a href="https://walmart.com/ip/123">Walmart</a>
        <a href="https://libro.fm/audiobooks/123">Libro.fm</a>
        <a href="https://buttondown.com/example?referral_code=abcdef">Newsletter signup</a>
        """
        self.assertEqual(checker.check_other_programs(html), [])

    def test_declared_link_requires_sponsored_and_visible_disclosure(self):
        html = """
        <meta name="description" content="I may earn a commission on qualifying purchases through Libro.fm links.">
        <a href="https://www.awin1.com/awclick.php?mid=123" data-affiliate-program="libro">Libro.fm</a>
        """
        self.assertEqual(
            checker.check_other_programs(html),
            [
                "libro affiliate link is missing rel=sponsored on https://www.awin1.com/awclick.php?mid=123",
                "missing required libro affiliate disclosure",
            ],
        )

    def test_opaque_sponsored_link_needs_a_program(self):
        html = '<a href="https://www.awin1.com/awclick.php?mid=123" rel="sponsored">Audiobook</a>'
        self.assertIn("no recognized affiliate program", checker.check_other_programs(html)[0])
