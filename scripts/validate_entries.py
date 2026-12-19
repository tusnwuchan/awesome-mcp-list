"""Check a proposed README for new duplicate MCP server listings."""

import argparse
import re
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

# Only the first link in a server bullet identifies the listing. Badges and
# links in the description may refer to a different repository.
ENTRY = re.compile(
    r"^\s*[-*+]\s+(?:\*\*)?\[[^\]]+\]\(https?://(?:www\.)?github\.com/"
    r"([\w-]+)/([\w.-]+)(/[^?#)\s]*)?(?:[?#][^)\s]*)?\)",
    re.IGNORECASE | re.ASCII,
)


def listings(lines):
    locations = defaultdict(list)
    for number, line in enumerate(lines, 1):
        match = ENTRY.match(line)
        if match:
            owner, repo, path = match.groups()
            # Different server directories in the same monorepo are valid.
            key = f"{owner.lower()}/{repo.lower().removesuffix('.git')}"
            locations[key + (path or "").rstrip("/")].append(number)
    return locations


def duplicates(before, after):
    """Yield the repository, offending line and first retained line."""
    previous = listings(before)
    # Prefer unchanged lines as references even if a duplicate precedes them.
    unchanged = set()
    for block in SequenceMatcher(None, before, after, autojunk=False).get_matching_blocks():
        unchanged.update(range(block.b + 1, block.b + block.size + 1))

    for key, numbers in listings(after).items():
        allowed = max(1, len(previous[key]))
        if len(numbers) > allowed:
            numbers.sort(key=lambda n: n not in unchanged)
            for number in numbers[allowed:]:
                yield key, number, numbers[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="README from the target branch")
    parser.add_argument("proposed", type=Path, nargs="?", default=Path("README.md"))
    args = parser.parse_args()
    before = args.base.read_text(encoding="utf-8").splitlines()
    after = args.proposed.read_text(encoding="utf-8").splitlines()
    errors = list(duplicates(before, after))
    for key, line, original in errors:
        print(f"README.md:{line}: {key} is already listed at README.md:{original}")
    print(f"New duplicate listings: {len(errors)}")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
