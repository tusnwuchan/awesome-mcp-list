import unittest

from scripts.validate_entries import duplicates


def entry(repo, description="Example server."):
    return f"-   **[example](https://github.com/{repo})**: {description}"


class DuplicateTests(unittest.TestCase):
    def test_unique_addition(self):
        self.assertEqual(list(duplicates([], [entry("a/one"), entry("b/one")])), [])

    def test_duplicate_in_another_category(self):
        base = ["### Search", entry("Org/Server"), "### Utilities"]
        for url in ["org/server/", "ORG/server.git", "org/server?tab=readme#usage"]:
            with self.subTest(url=url):
                proposed = base + [entry(url, "Different description.")]
                self.assertEqual(list(duplicates(base, proposed)), [("org/server", 4, 2)])

    def test_insertion_before_original(self):
        base = ["### Search", entry("org/server")]
        proposed = [entry("Org/Server"), *base]
        self.assertEqual(list(duplicates(base, proposed)), [("org/server", 1, 3)])

    def test_two_copies_in_one_submission(self):
        proposed = [entry("org/new"), entry("org/new")]
        self.assertEqual(list(duplicates([], proposed)), [("org/new", 2, 1)])

    def test_move_and_description_edit(self):
        base = [entry("org/server"), "### Search"]
        proposed = ["### Search", entry("org/server", "Updated.")]
        self.assertEqual(list(duplicates(base, proposed)), [])

    def test_existing_duplicates_only_fail_when_count_increases(self):
        base = [entry("a/b"), entry("a/b")]
        self.assertEqual(list(duplicates(base, base + [entry("c/d")])), [])
        self.assertEqual(list(duplicates(base, base + [entry("a/b")])), [("a/b", 3, 1)])

    def test_distinct_monorepo_servers(self):
        base = [entry("org/servers/tree/main/src/fetch")]
        proposed = base + [entry("org/servers/tree/main/src/memory")]
        self.assertEqual(list(duplicates(base, proposed)), [])

    def test_ignore_badges_and_secondary_links(self):
        other = "[project](https://github.com/org/other)"
        base = [entry("org/main", other), "See " + other]
        self.assertEqual(list(duplicates(base, base + [entry("org/other")])), [])
