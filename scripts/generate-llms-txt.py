#!/usr/bin/env python3
"""Regenerate llms.txt from docs.json navigation and page frontmatter.

Mintlify serves a custom llms.txt at the project root in place of its
auto-generated file, so this must be re-run whenever navigation changes:

    python3 scripts/generate-llms-txt.py
"""

import json
import os
import re
import sys

SITE = "https://docs.bondsports.co"
SUMMARY = (
    "Bond Sports public REST APIs and a browser Auth SDK for building rental "
    "booking flows, program discovery pages, cart management, and checkout "
    "experiences. All endpoints share the base URL "
    "https://public.api.bondsports.co and the /v1/organization/{organizationId}/ "
    "path prefix."
)


def read_meta(page):
    """Return (title, description) for a page path, reading MDX frontmatter."""
    path = f"{page}.mdx"
    if not os.path.exists(path):
        return None, None
    match = re.match(r"^---\n(.*?)\n---", open(path, encoding="utf-8").read(), re.S)
    if not match:
        return None, None
    block = match.group(1)

    def field(name):
        found = re.search(rf'^{name}:\s*"?(.*?)"?\s*$', block, re.M)
        return found.group(1).strip() if found else None

    # API reference pages carry no description; their openapi operation is the
    # most useful one-line summary for an LLM index.
    return field("title"), field("description") or field("openapi")


def render_groups(groups, depth, lines, missing):
    for group in groups:
        pages = [p for p in group["pages"] if not isinstance(p, dict)]
        subgroups = [p for p in group["pages"] if isinstance(p, dict)]

        lines.append(f"{'#' * depth} {group['group']}")
        lines.append("")

        for page in pages:
            title, description = read_meta(page)
            if title is None:
                missing.append(page)
                title = page.rsplit("/", 1)[-1].replace("-", " ").capitalize()
            entry = f"- [{title}]({SITE}/{page})"
            if description:
                entry += f": {description}"
            lines.append(entry.rstrip())

        if pages:
            lines.append("")

        render_groups(subgroups, depth + 1, lines, missing)


def main():
    config = json.load(open("docs.json", encoding="utf-8"))
    lines = [f"# {config['name']}", "", f"> {SUMMARY}", ""]
    missing = []

    render_groups(config["navigation"]["groups"], 2, lines, missing)

    lines += [
        "## Optional",
        "",
        f"- [Full documentation in one file]({SITE}/llms-full.txt): every page concatenated for LLM context.",
        "- [OpenAPI specification](https://public.api.bondsports.co/public-api/bond-public-api.json): machine-readable Bond Public API spec.",
        "- [Swagger UI](https://public.api.bondsports.co/public-api/): interactive endpoint explorer.",
        "",
    ]

    output = "\n".join(lines)
    open("llms.txt", "w", encoding="utf-8").write(output)
    print(f"Wrote llms.txt ({len(output.encode())} bytes)")

    if missing:
        print("Warning: no frontmatter found for:", ", ".join(missing), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
