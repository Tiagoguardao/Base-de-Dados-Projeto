"""Check the project data and follow all distinct local HTML links."""

import ast
from collections import deque
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag

from app import APP, VINTAGES_PER_PAGE
import db
from queries import QUERIES


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href", "")
            if href.startswith("/") and not href.startswith("//"):
                self.urls.add(urldefrag(href)[0])


def verify_sql_calls():
    calls = ast.walk(ast.parse(Path(__file__).with_name("app.py").read_text()))
    dynamic = 0
    for node in calls:
        if not isinstance(node, ast.Call) or ast.unparse(node.func) != "db.execute":
            continue
        sql = node.args[0]
        if isinstance(sql, ast.Constant):
            assert isinstance(sql.value, str)
            assert sql.value.count("?") == (len(node.args[1].elts) if len(node.args) > 1 else 0)
            dynamic += bool(len(node.args) > 1)
        else:
            assert [ast.unparse(arg) for arg in node.args] == ["query.sql", "query.parameters"]
    for query in QUERIES:
        assert query.sql.count("?") == len(query.parameters), query.title
    return dynamic


def verify_data():
    with APP.app_context():
        assert db.execute("PRAGMA quick_check").fetchone()[0] == "ok"
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        assert db.execute("SELECT COUNT(*) FROM WINE").fetchone()[0] == 1007
        expected = {
            "/wines/": db.execute("SELECT COUNT(*) FROM WINE").fetchone()[0],
            "/wineries/": db.execute("SELECT COUNT(*) FROM WINERY").fetchone()[0],
            "/regions/": db.execute("SELECT COUNT(*) FROM REGION").fetchone()[0],
            "/countries/": db.execute("SELECT COUNT(*) FROM COUNTRY").fetchone()[0],
            "/grapes/": db.execute("SELECT COUNT(*) FROM GRAPE").fetchone()[0],
            "/dishes/": db.execute("SELECT COUNT(*) FROM HARMONIZATION").fetchone()[0],
            "/vintages/": db.execute("SELECT COUNT(*) FROM VINTAGE").fetchone()[0],
            "/queries/": len(QUERIES),
        }
        query_counts = [len(db.execute(query.sql, query.parameters).fetchall()) for query in QUERIES]
        last_vintage_page = (expected["/vintages/"] + VINTAGES_PER_PAGE - 1) // VINTAGES_PER_PAGE
    return expected, query_counts, last_vintage_page


def verify_links(client):
    visited = {"/"}
    queue = deque(visited)
    while queue:
        url = queue.popleft()
        response = client.get(url)
        assert response.status_code == 200, (url, response.status_code)
        links = Links()
        links.feed(response.get_data(as_text=True))
        next_urls = links.urls - visited
        queue.extend(next_urls)
        visited.update(next_urls)
    return visited


def main():
    APP.config["TESTING"] = True
    client = APP.test_client()
    dynamic_sql = verify_sql_calls()
    expected, query_counts, last_vintage_page = verify_data()
    visited = verify_links(client)
    for prefix, expected_count in expected.items():
        actual = sum(url.startswith(prefix) for url in visited)
        assert actual == expected_count, (prefix, expected_count, actual)
    for page in range(2, last_vintage_page + 1):
        assert f"/vintages?page={page}" in visited

    for path in ("/wines/0", "/wines/invalid", "/wineries/0", "/regions/0",
                 "/countries/ZZZ", "/grapes/nonexistent", "/dishes/nonexistent",
                 "/vintages/0/2000", "/vintages/100001/invalid", "/vintages?page=invalid",
                 "/vintages?page=0", "/vintages?page=999999", "/queries/0", "/queries/11",
                 "/wines/9223372036854775808"):
        assert client.get(path).status_code == 404, path
    for path in ("/GRAPE", "/GRAPE/Syrah/Shiraz", "/HARMONIZATION",
                 "/HARMONIZATION/Beef", "/vintages/100001/N.V.", "/static/style.css"):
        assert client.get(path).status_code == 200, path

    print(f"HTTP 200 on {len(visited):,} distinct linked pages and URLs.")
    print("Detail pages per route:", expected)
    print("Results per query:", query_counts)
    print(f"Checked {dynamic_sql} parameterized app SQL calls and all query bindings.")
    print("Database integrity, foreign keys, compatibility URLs and 404 cases passed.")


if __name__ == "__main__":
    main()
