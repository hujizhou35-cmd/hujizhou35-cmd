"""Fetch public GitHub profile activity and a fixed set of project releases."""

from datetime import UTC, datetime, timedelta
from html.parser import HTMLParser
import json
import os
import re
import subprocess
from urllib.request import Request, urlopen


OWNER = "hujizhou35-cmd"
QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    login
    repositories(first: 100, after: $cursor, privacy: PUBLIC, isFork: false,
                 ownerAffiliations: OWNER, orderBy: {field: CREATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        databaseId name description visibility isFork stargazerCount createdAt
        primaryLanguage { name }
        latestRelease { publishedAt url isDraft isPrerelease }
      }
    }
  }
}
"""


class Calendar(HTMLParser):
    """Join date cells to their exact counts, independent of grid order."""

    def __init__(self):
        super().__init__()
        self.cells = {}
        self.counts = {}
        self.tip = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs:
            self.cells[attrs["data-date"]] = attrs["id"]
        if tag == "tool-tip":
            self.tip = attrs.get("for")

    def handle_data(self, data):
        if self.tip:
            match = re.match(r"(No|[0-9,]+) contributions? on ", data.strip())
            if match:
                n = match[1]
                self.counts[self.tip] = 0 if n == "No" else int(n.replace(",", ""))

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tip = None


def _days(today):
    # The default rolling calendar spans New Year. Never send credentials here.
    request = Request(
        f"https://github.com/users/{OWNER}/contributions",
        headers={"Accept-Language": "en-US", "User-Agent": "GitHub-profile-calendar"},
    )
    calendar = Calendar()
    with urlopen(request, timeout=35) as response:
        calendar.feed(response.read().decode("utf-8"))
    calendar.close()
    result = {}
    for offset in range(182, 0, -1):
        day = (today - timedelta(days=offset)).isoformat()
        try:
            result[day] = calendar.counts[calendar.cells[day]]
        except KeyError as error:
            raise ValueError(f"Missing contribution count for {day}") from error
    return result


def _catalog(cursor):
    payload = json.dumps({"query": QUERY, "variables": {"login": OWNER, "cursor": cursor}}).encode()
    token = os.getenv("GITHUB_TOKEN")
    if token:
        request = Request(
            "https://api.github.com/graphql", data=payload,
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        )
        with urlopen(request, timeout=35) as response:
            return json.load(response)
    return json.loads(subprocess.check_output(
        ["gh", "api", "graphql", "--input", "-"], input=payload, timeout=60,
    ))


def _project(node):
    # The public-only query and the local check are both intentional.
    name=node["name"]
    if node["visibility"]!="PUBLIC" or node["isFork"] or name.casefold()==OWNER.casefold():
        return None
    if not re.fullmatch(r"[A-Za-z0-9_.-]+",name) or name in {".",".."}:
        raise ValueError("Unexpected project name")
    stars=node["stargazerCount"]
    if type(stars)!=int or stars<0:
        raise ValueError("Missing star count")
    release=node.get("latestRelease")
    if release and not release["isDraft"] and not release["isPrerelease"]:
        url=release["url"]
        if not url.startswith(f"https://github.com/{OWNER}/{name}/releases/tag/"):
            raise ValueError("Unexpected release URL")
        stamp=datetime.fromisoformat(release["publishedAt"]).astimezone(UTC)
        release={"date":stamp.date().isoformat(),"published":stamp.isoformat(),"url":url}
    else:
        release=None
    return {"name":name, "id":node["databaseId"], "stars":stars,
            "language":(node.get("primaryLanguage") or {}).get("name") or "Other",
            "description":node.get("description") or "", "created":node["createdAt"],
            "release":release}


def _repos():
    projects=[]
    cursor=None
    seen=set()
    while True:
        page=_catalog(cursor)
        if page.get("errors"):
            raise ValueError("Incomplete GitHub GraphQL response")
        user=page["data"]["user"]
        if user["login"]!=OWNER:
            raise ValueError("Unexpected repository owner")
        conn=user["repositories"]
        for node in conn["nodes"]:
            item=_project(node)
            if item is not None:
                projects.append(item)
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor=conn["pageInfo"]["endCursor"]
        if not cursor or cursor in seen:
            raise ValueError("Incomplete pagination")
        seen.add(cursor)
    if not projects or len({p["id"] for p in projects})!=len(projects):
        raise ValueError("Empty or duplicate inventory")
    return sorted(projects,key=lambda p:p["created"],reverse=True)


def get_snapshot():
    today=datetime.now(UTC).date()
    return {"days":_days(today),"repos":_repos()}
