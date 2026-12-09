"""Render a GitHub activity card using public REST API data."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from html import escape
from itertools import count
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

OUTPUT = Path(__file__).resolve().parents[1] / "assets/statistics/public-activity.svg"
API = "https://api.github.com"


@dataclass(frozen=True)
class Stats:
    source_repositories: int
    pull_requests: int
    languages: tuple[tuple[str, int], ...]


def get_json(path, **params):
    request = Request(
        f"{API}{path}?{urlencode(params)}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "github-profile-stats",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    if token := os.environ.get("GH_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urlopen(request, timeout=25) as response:
            return json.load(response), response.headers.get("Link", "")
    except HTTPError as error:
        raise ValueError(f"GitHub API returned HTTP {error.code} for {path}") from None
    except (URLError, TimeoutError) as error:
        raise ValueError(f"Could not reach GitHub API for {path}") from error


def collect(login):
    if not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,38})", login):
        raise ValueError("Expected a GitHub username")

    sources = {}
    for page in count(1):
        repos, links = get_json(
            f"/users/{login}/repos", type="owner", per_page=100, page=page
        )
        if not isinstance(repos, list):
            raise ValueError("Unexpected GitHub repository response")
        for repo in repos:
            if (repo.get("visibility") == "public"
                    and repo.get("private") is False
                    and repo.get("fork") is False
                    and repo.get("owner", {}).get("login", "").casefold() == login.casefold()):
                sources[repo["id"]] = repo.get("language")
        if 'rel="next"' not in links:
            break

    # Search GitHub's public index across owners, including public forks.
    prs, _ = get_json(
        "/search/issues", q=f"author:{login} is:pr is:public", per_page=1
    )
    total = prs.get("total_count")
    if prs.get("incomplete_results") is not False or type(total) is not int or total < 0:
        raise ValueError("GitHub did not return a complete public pull request count")

    distribution = Counter(
        language for language in sources.values() if isinstance(language, str) and language
    )
    top_languages = sorted(distribution.items(), key=lambda item: (-item[1], item[0]))[:3]
    return Stats(len(sources), total, tuple(top_languages))


def render(stats):
    summary = "".join(f" {language}: {number}." for language, number in stats.languages)
    repo_label = "repository" if stats.source_repositories == 1 else "repositories"
    pr_label = "request" if stats.pull_requests == 1 else "requests"
    description = escape(
        f"{stats.source_repositories} public {repo_label} excluding forks. "
        f"{stats.pull_requests} public pull {pr_label} authored. "
        + (f"Top primary languages by repository count.{summary}" if summary
           else "No primary languages reported.")
    )
    language_rows = []
    for index, (language, number) in enumerate(stats.languages):
        y = 76 + index * 26
        # Keep long Linguist names inside the language column.
        label = language if len(language) <= 17 else f"{language[:16]}…"
        language_rows.append(
            f'    <text x="338" y="{y}">{escape(label)}</text>\n'
            f'    <text x="565" y="{y}" text-anchor="end" fill="#85DCC9">{number:,}</text>'
        )
    languages = "\n".join(language_rows) or '    <text x="338" y="76">No language data</text>'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="590" height="161" viewBox="0 0 590 161" role="img" aria-labelledby="title desc">
  <title id="title">Public GitHub activity</title>
  <desc id="desc">{description}</desc>
  <rect x=".5" y=".5" width="589" height="160" rx="12" fill="#0B151B" stroke="#304642"/>
  <path d="M24 27h15" stroke="#03C39A" stroke-width="2"/>
  <path d="M163 53v82m147-108v108" stroke="#304642"/>
  <g font-family="system-ui, sans-serif">
    <g fill="#ADBDB7" font-size="17">
      <text x="24" y="113">Public source</text>
      <text x="24" y="134">repositories</text>
      <text x="183" y="113">Public pull</text>
      <text x="183" y="134">requests</text>
      <text x="338" y="38">Top primary languages</text>
    </g>
    <g fill="#F5F6F4" font-size="39" font-weight="600">
      <text x="24" y="85">{stats.source_repositories:,}</text>
      <text x="183" y="85">{stats.pull_requests:,}</text>
    </g>
    <g fill="#F5F6F4" font-size="19">
{languages}
    </g>
  </g>
</svg>
"""


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("login", help="GitHub username")
    args = parser.parse_args()
    try:
        content = render(collect(args.login))
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        parser.exit(1, f"Could not refresh profile statistics. {error}\n")
    if OUTPUT.exists() and OUTPUT.read_text(encoding="utf-8") == content:
        print("Public activity is up to date.")
        return
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(content, encoding="utf-8", newline="\n")
    print("Updated public activity SVG.")


if __name__ == "__main__":
    main()
