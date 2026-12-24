"""Run directly from the repository root with PYTHONPATH=."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

from app import Author, MEDIA, Probe, reset

BOOKS = "/api/books/"
BOOK = BOOKS + "1/"
AUTHOR = "/api/authors/1/"
UNKNOWN = '"https://example.invalid/unsupported"'
NEW = {"type": "Book", "attributes": {"title": "New"}}
ONE = {"type": "Book", "id": "1"}
ADA = {"type": "Author", "id": "1"}


def fields(resource):
    return sorted(set(resource.get("attributes", {})) | set(resource.get("relationships", {})))


def identifiers(resources):
    return sorted((r["type"], r["id"]) for r in resources)


def audit(probe):
    results = []
    request = probe.request

    def check(key, section, rule, expected, actual):
        results.append(dict(key=key, section=section, rule=rule, expected=expected,
                            actual=actual, passed=expected == actual))

    def status(key, section, rule, expected, *args, **kwargs):
        reset(probe.engine)
        check(key, section, rule, expected, request(*args, **kwargs)[0])

    negotiation = "content-negotiation-servers"
    for name, parameter in [("charset", "charset=utf-8"), ("ext", "ext=" + UNKNOWN)]:
        invalid = MEDIA + "; " + parameter
        status("accept-" + name, negotiation, "GET only unacceptable " + name, 406, BOOK, accept=invalid)
        status("post-" + name, negotiation, "POST with invalid Content-Type " + name, 415,
               BOOKS, "POST", NEW, content_type=invalid)
    status("mixed", negotiation, "Accept also has a valid alternative", 200, BOOK,
           accept=MEDIA + "; ext=" + UNKNOWN + ", " + MEDIA)
    status("profile", negotiation, "Ignore unknown Accept profile", 200, BOOK,
           accept=MEDIA + "; profile=" + UNKNOWN)

    reset(probe.engine)
    code, headers, doc = request(BOOK)
    resource = doc["data"]
    check("media", "content-negotiation-all", "GET Content-Type", MEDIA, headers["Content-Type"])
    check("identity", "document-resource-object-identification", "GET Book 1", (200, "Book", "1"),
          (code, resource["type"], resource["id"]))
    link = resource["links"]["self"]
    check("resource-self", "document-resource-object-links", "Follow Book self", "1",
          request(link)[2]["data"]["id"])
    code, headers, doc = request(BOOKS + "99/")
    check("missing", "fetching-resources-responses-404", "GET absent book", 404, code)
    errors = doc.get("errors", [])
    check("errors", "error-objects", "404 errors array with string statuses if supplied", True,
          isinstance(errors, list) and bool(errors) and "data" not in doc and
          all(isinstance(e, dict) and bool(e) and isinstance(e.get("status", ""), str) for e in errors))
    check("error-media", "content-negotiation-all", "404 Content-Type", MEDIA, headers["Content-Type"])

    status("query", "query-parameters-custom", "GET ?bogus=1", 400, BOOKS + "?bogus=1")
    status("sort", "fetching-sorting", "GET ?sort=bogus", 400, BOOKS + "?sort=bogus")
    status("include", "fetching-includes", "GET ?include=bogus", 400, BOOKS + "?include=bogus")
    status("nested-invalid", "fetching-includes", "GET ?include=author.bogus", 400,
           BOOKS + "?include=author.bogus")
    ordered = request(BOOKS + "?sort=-title")[2]["data"]
    check("order", "fetching-sorting", "Descending title", ["3", "1", "2"], [r["id"] for r in ordered])
    for key, path, expected in [
        ("empty", BOOK + "?include=", []),
        ("null", BOOKS + "3/?include=author", []),
        ("shared", BOOKS + "?include=author", [("Author", "1")]),
        ("nested", AUTHOR + "?include=books.author", [("Book", "1"), ("Book", "2")]),
    ]:
        code, _, doc = request(path)
        included = doc.get("included")
        actual = identifiers(included) if isinstance(included, list) else included
        check(key, "document-compound-documents" if key == "nested" else "fetching-includes",
              "Unique included for " + path, (200, expected), (code, actual))
    for value in ("title", ""):
        path = BOOKS + "?fields%5BBook%5D=" + value
        doc = request(path)[2]
        check("fields-" + (value or "empty"), "fetching-sparse-fieldsets",
              "Book fields limited to " + (value or "none"), [],
              sorted({f for r in doc["data"] for f in fields(r) if f != value}))
    doc = request(BOOK + "?include=author&fields%5BAuthor%5D=name")[2]
    check("included-fields", "fetching-sparse-fieldsets", "Extra fields on included Author", [],
          sorted(set(fields(doc["included"][0])) - {"name"}))
    page = request(BOOKS + "?sort=title&page%5Blimit%5D=1")[2]
    next_link = urlsplit(page["links"]["next"])
    following = request(next_link.path + "?" + next_link.query)[2]
    check("page", "fetching-pagination", "Next page follows title order", [["2"], ["1"]],
          [[r["id"] for r in d["data"]] for d in (page, following)])

    for name, path, expected in [
        ("author", BOOK, ADA), ("books", AUTHOR, [ONE, dict(ONE, id="2")]),
        ("unassigned", BOOKS + "3/", None), ("empty-books", "/api/authors/2/", []),
    ]:
        rel = "books" if isinstance(expected, list) else "author"
        obj = request(path)[2]["data"]["relationships"][rel]
        # A links-only relationship is legal. Verify its linkage on an
        # explicit include as well, so omission never drops a test case.
        included = request(path + "?include=" + rel)[2]["data"]["relationships"][rel]
        check("inline-" + name, "document-resource-object-linkage", "Inline " + path + rel,
              (True, expected), ("data" not in obj or obj["data"] == expected, included["data"]))
        target = obj["links"]["self"]
        code, _, doc = request(target)
        data = doc.get("data", "missing") if isinstance(doc, dict) else "no document"
        items = data if isinstance(data, list) else [data]
        if any(isinstance(i, dict) and set(i) - {"id", "type", "meta"} for i in items):
            data = "full resources"
        check("self-" + name, "fetching-relationships-responses-200", "GET " + target,
              (200, expected), (code, data))

    rel = request(BOOK)[2]["data"]["relationships"]["author"]
    related_path = rel["links"].get("related")
    code, _, related = request(related_path or BOOK + "author")
    check("related", "document-resource-object-related-resource-links", "Follow related to full author",
          (BOOK + "author", 200, "Ada"), (related_path, code, related["data"]["attributes"]["name"]))
    sparse = request(BOOK + "?include=author&fields%5BBook%5D=title")[2]
    check("sparse-include", "fetching-sparse-fieldsets", "Preserve requested include without extra fields",
          (["title"], [("Author", "1")]), (fields(sparse["data"]), identifiers(sparse["included"])))

    create = "crud-creating-responses-"
    update = "crud-updating-responses-"
    status("client-id", "crud-creating-client-ids", "Reject disabled client UUIDs", 403,
           BOOKS, "POST", dict(NEW, id="550e8400-e29b-41d4-a716-446655440000"))
    status("create-type", create + "409", "POST Author to books", 409, BOOKS, "POST", {"type": "Author"})
    status("patch-type", update + "409", "PATCH Book 1 with Author type", 409, BOOK, "PATCH", ADA)
    status("patch-id", update + "409", "PATCH Book 1 with id 2", 409, BOOK, "PATCH", dict(ONE, id="2"))
    status("patch-missing", update + "404", "PATCH absent Book 99", 404, BOOKS + "99/", "PATCH", dict(ONE, id="99"))
    missing = {"author": {"data": dict(ADA, id="99")}}
    status("create-ref", create + "404", "POST references absent Author", 404, BOOKS, "POST",
           dict(NEW, relationships=missing))
    check("atomic-create", "crud", "Failed create leaves both collections unchanged", (3, 2),
          (len(request(BOOKS)[2]["data"]), len(request("/api/authors/")[2]["data"])))
    status("patch-ref", update + "404", "PATCH references absent Author", 404, BOOK, "PATCH",
           dict(NEW, id="1", relationships=missing))
    check("atomic", "crud", "No title change after invalid relationship", "B",
          request(BOOK)[2]["data"]["attributes"]["title"])

    reset(probe.engine)
    change = dict(NEW, id="1", relationships={"author": {"data": dict(ADA, id="2")}})
    code, _, _ = request(BOOK, "PATCH", change)
    reread = request(BOOK + "?include=author")[2]["data"]
    author = reread["relationships"]["author"].get("data") or {}
    state = (reread["attributes"]["title"], author.get("id"))
    check("replace", "crud-updating-resource-relationships", "Replace author and title",
          (True, "New", "2"), (code in (200, 204), *state))

    for action in ("link", "unlink"):
        reset(probe.engine)
        with patch.object(Author, "_s_check_instance_access", lambda self, op: op != action):
            code, _, _ = request(BOOK, "PATCH", change)
        unchanged = request(BOOK + "?include=author")[2]["data"]
        check("deny-" + action, "crud", "Denied " + action + " rolls back both changes",
              (403, "B", ADA), (code, unchanged["attributes"]["title"],
                                unchanged["relationships"]["author"]["data"]))

    reset(probe.engine)
    code, _, doc = request(BOOKS, "POST", dict(NEW, relationships={"author": {"data": ADA}}))
    created_path = doc["data"]["links"]["self"]
    check("post-link", "crud-creating", "Link existing author without creating another",
          (201, ADA, 2), (code, request(created_path + "?include=author")[2]["data"]["relationships"]["author"]["data"],
                          len(request("/api/authors/")[2]["data"])))

    reset(probe.engine)
    many = {"type": "Author", "id": "1", "relationships": {"books": {"data": [ONE]}}}
    code, _, _ = request(AUTHOR, "PATCH", many)
    check("replace-many", "crud-updating-resource-relationships", "Replace author books with Book 1",
          (True, [ONE]), (code in (200, 204), request(AUTHOR + "?include=books")[2]["data"]["relationships"]["books"]["data"]))

    reset(probe.engine)
    code, _, _ = request(BOOK, "PATCH", dict(ONE, relationships={"author": {"data": None}}))
    check("clear", "crud-updating-resource-relationships", "Clear Book 1 author",
          (True, None), (code in (200, 204), request(BOOK + "?include=author")[2]["data"]["relationships"]["author"]["data"]))

    reset(probe.engine)
    for key, method, book_id in [("duplicate", "POST", "1"), ("nonmember", "DELETE", "3")]:
        code, _, _ = request(AUTHOR + "books", method, [dict(ONE, id=book_id)])
        books = request(AUTHOR + "?include=books")[2]["data"]["relationships"]["books"]["data"]
        check(key, "crud-updating-to-many-relationships", method + " leaves membership unchanged",
              (True, ["1", "2"]), (code in (200, 204), sorted(b["id"] for b in books)))

    reset(probe.engine)
    code, headers, doc = request(BOOKS, "POST", NEW)
    created = doc.get("data", {})
    check("create", create + "201", "Server assigns a string ID", (201, "Book", True),
          (code, created.get("type"), isinstance(created.get("id"), str)))
    if "Location" in headers and "self" in created.get("links", {}):
        check("location", create + "201", "Location matches resource self", headers["Location"],
              created["links"]["self"])
    reset(probe.engine)
    code, _, _ = request(BOOK, "PATCH", dict(NEW, id="1"))
    changed = request(BOOK + "?include=author")[2]["data"]
    check("preserve", "crud-updating-resource-relationships", "Change title and preserve author",
          (True, "New", ADA), (code in (200, 204), changed["attributes"]["title"],
                               changed["relationships"]["author"]["data"]))
    code, _, doc = request(BOOK, "DELETE")
    check("delete", "crud-deleting-responses-204", "Delete book then GET", (True, 404),
          ((code == 204 and doc is None) or (code == 200 and isinstance(doc, dict)), request(BOOK)[0]))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("adapter", choices=["flask", "fastapi"])
    parser.add_argument("--mode", choices=["legacy", "strict"], help="override server mode")
    parser.add_argument("--strict", action="store_true", help="exit 1 for any failed spec check")
    parser.add_argument("--report", type=Path, help="write all observations as JSON")
    args = parser.parse_args()
    rows = audit(Probe(args.adapter, args.mode))
    if args.report:
        args.report.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print("PASS" if row["passed"] else "FAIL", row["key"], row["rule"],
              "expected", json.dumps(row["expected"]), "observed",
              json.dumps(row["actual"], ensure_ascii=False))
    failures = sum(not r["passed"] for r in rows)
    print(f"{args.adapter}: {failures} failures / {len(rows)} checks")
    raise SystemExit(int(args.strict and failures > 0))
