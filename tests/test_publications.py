from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError

from scripts import update_publications as updater


def scholar_row(identifier="paper", year="2026", title="A <u>Te</u>mporal Model &amp; More"):
    return f"""<tr class="gsc_a_tr"><td class="gsc_a_t">
      <a class="gsc_a_at" href="/citations?view_op=view_citation&amp;citation_for_view={updater.SCHOLAR_ID}:{identifier}">{title}</a>
      <div class="gs_gray">A Author, T Fontanini, B Author</div>
      <div class="gs_gray">Example Journal 12, 1–9<span class="gs_oph">, {year}</span></div>
      </td><td class="gsc_a_c"><a>99</a></td>
      <td class="gsc_a_y"><span class="gsc_a_h">{year}</span></td></tr>"""


def saved_data():
    return {
        "source": updater.SCHOLAR_URL,
        "fetched_at": "2026-12-02T12:00:00+00:00",
        "publications": updater.parse_publications(scholar_row()),
    }


class PublicationTests(unittest.TestCase):
    def test_reads_scholar_markup_without_hidden_year_or_citation_count(self):
        paper, = updater.parse_publications(scholar_row())
        self.assertEqual(paper["title"], "A Temporal Model & More")
        self.assertEqual(paper["authors"], "A Author, T Fontanini, B Author")
        self.assertEqual(paper["venue"], "Example Journal 12, 1–9")
        self.assertEqual(paper["year"], 2026)
        self.assertTrue(paper["url"].startswith("https://scholar.google.com/citations?"))

    def test_orders_newest_first_limits_and_deduplicates(self):
        page = scholar_row("old", "2025") + scholar_row("new", "2027") + scholar_row("new", "2027")
        papers = updater.parse_publications(page, limit=2)
        self.assertEqual([paper["year"] for paper in papers], [2027, 2025])
        self.assertEqual(len(updater.parse_publications(page, limit=1)), 1)

    def test_undated_publications_are_kept_after_dated_ones(self):
        papers = updater.parse_publications(scholar_row("undated", "") + scholar_row())
        self.assertEqual([paper["year"] for paper in papers], [2026, None])

    def test_blocked_empty_or_incomplete_responses_are_rejected(self):
        for page in ["<html>Verify you are human</html>", "", scholar_row()[:-5]]:
            with self.subTest(page=page), self.assertRaises(ValueError):
                updater.parse_publications(page)

    def test_unexpected_year_and_wrong_profile_are_rejected(self):
        for page in [scholar_row(year="unknown"), scholar_row().replace(updater.SCHOLAR_ID, "someone_else")]:
            with self.subTest(page=page), self.assertRaises(ValueError):
                updater.parse_publications(page)

    def test_render_escapes_remote_text_and_highlights_author(self):
        data = saved_data()
        data["publications"][0]["title"] = '<script>alert("test")</script> & a paper'
        data["publications"][0]["authors"] = '<img src=x>, Tomaso Fontanini'
        rendered = updater.render_publications(data)
        self.assertNotIn("<script>", rendered)
        self.assertNotIn("<img ", rendered)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertIn("<strong>Tomaso Fontanini</strong>", rendered)
        self.assertIn('<time datetime="2026-12-02">2 December 2026</time>', rendered)

    def test_rejects_unsafe_urls(self):
        for url in ["javascript:alert(1)", "https://example.com/citations", "https://scholar.google.com@evil.example/citations"]:
            data = deepcopy(saved_data())
            data["publications"][0]["url"] = url
            with self.subTest(url=url), self.assertRaises(ValueError):
                updater.render_publications(data)

    def test_replaces_only_the_generated_region_and_is_repeatable(self):
        original = "Biography\n" + updater.START + "\nold list\n" + updater.END + "\nContact"
        updated = updater.update_page(original, saved_data())
        self.assertTrue(updated.startswith("Biography\n" + updater.START))
        self.assertTrue(updated.endswith(updater.END + "\nContact"))
        self.assertNotIn("old list", updated)
        self.assertEqual(updater.update_page(updated, saved_data()), updated)
        with self.assertRaises(ValueError):
            updater.update_page("No generated region", saved_data())
        with self.assertRaises(ValueError):
            updater.update_page(updater.END + updater.START, saved_data())


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = saved_data()
        self.cache = self.root / "data" / "publications.json"
        self.cache.parent.mkdir()
        self.cache.write_text(json.dumps(self.data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        self.index = self.root / "index.html"
        self.index.write_text(updater.update_page(updater.START + updater.END, self.data), encoding="utf-8")
        self.before = (self.index.read_bytes(), self.cache.read_bytes())
        self.output = StringIO()
        self.enterContext(patch.object(updater, "ROOT", self.root))
        self.enterContext(redirect_stderr(self.output))
        self.enterContext(redirect_stdout(self.output))

    @patch.object(updater, "fetch_publications", side_effect=URLError("blocked"))
    def test_failed_fetch_leaves_saved_files_intact(self, fetch):
        self.assertEqual(updater.main([]), 1)
        self.assertEqual((self.index.read_bytes(), self.cache.read_bytes()), self.before)

    @patch.object(updater, "fetch_publications", side_effect=URLError("blocked"))
    def test_allowed_stale_data_keeps_last_successful_sync_date(self, fetch):
        self.assertEqual(updater.main(["--allow-stale"]), 0)
        self.assertEqual((self.index.read_bytes(), self.cache.read_bytes()), self.before)
        self.assertIn("Using the last saved publication list", self.output.getvalue())

    @patch.object(updater, "fetch_publications")
    def test_offline_render_does_not_make_network_requests(self, fetch):
        self.assertEqual(updater.main(["--offline"]), 0)
        fetch.assert_not_called()

    @patch.object(updater, "fetch_publications")
    def test_successful_fetch_updates_both_data_and_page(self, fetch):
        fresh = deepcopy(self.data)
        fresh["fetched_at"] = "2026-12-09T12:00:00+00:00"
        fresh["publications"][0]["title"] = "New paper"
        fetch.return_value = fresh
        self.assertEqual(updater.main([]), 0)
        self.assertIn("New paper", self.index.read_text())
        self.assertEqual(json.loads(self.cache.read_text()), fresh)

    @patch.object(updater, "fetch_publications")
    def test_invalid_fetch_result_does_not_overwrite_either_file(self, fetch):
        fetch.return_value = {"publications": [], "fetched_at": self.data["fetched_at"]}
        self.assertEqual(updater.main([]), 1)
        self.assertEqual((self.index.read_bytes(), self.cache.read_bytes()), self.before)


if __name__ == "__main__":
    unittest.main()
