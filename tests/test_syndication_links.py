import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "fetch_syndication_links.py"
spec = importlib.util.spec_from_file_location("fetch_syndication_links", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def feed(*posts):
    return {"items": [
        {"id": id_, "url": f"https://joshuapsteele.com{path}",
         "_microblog": {"syndication": list(urls)}}
        for id_, path, urls in posts
    ]}


MASTODON = "https://mastodon.social/@joshuapsteele/1"
BLUESKY = "https://bsky.app/profile/did:plc:x/post/1"


class SyndicationLinksTests(unittest.TestCase):
    def test_posts_that_leave_the_feed_keep_their_links(self):
        first = module.generate(feed(("1", "/old/", [MASTODON])))
        second = module.generate(feed(("2", "/new/", [BLUESKY])), first["by_path"])
        self.assertEqual(second["by_path"]["/old/"], first["by_path"]["/old/"])
        self.assertEqual(second["by_path"]["/new/"]["bluesky"], BLUESKY)
        self.assertEqual(second["count"], 2)
        self.assertEqual(set(second["by_url"]), {
            "https://joshuapsteele.com/old/", "https://joshuapsteele.com/new/"})

    def test_new_links_win_and_missing_services_are_kept(self):
        first = module.generate(feed(("1", "/post/", [MASTODON, BLUESKY])))
        newer = "https://mastodon.social/@joshuapsteele/2"
        entry = module.generate(feed(("1", "/post/", [newer])), first["by_path"])["by_path"]["/post/"]
        self.assertEqual(entry["mastodon"], newer)
        self.assertEqual(entry["bluesky"], BLUESKY)
        self.assertEqual(len(entry["links"]), 3)

    def test_unreadable_existing_file_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "syndication.json"
            output.write_text("{broken")
            with mock.patch.object(module, "fetch_json", return_value=feed()), \
                    mock.patch.object(sys, "argv", ["x", "--output", str(output)]), \
                    mock.patch("sys.stderr"):
                self.assertEqual(module.main(), 1)
            self.assertEqual(output.read_text(), "{broken")


if __name__ == "__main__":
    unittest.main()
