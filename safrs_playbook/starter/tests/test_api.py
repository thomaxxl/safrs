import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from fastapi import HTTPException
from tempfile import TemporaryDirectory

import yaml
from fastapi.testclient import TestClient

work = TemporaryDirectory()
os.environ["STARTER_DB"] = str(Path(work.name) / "api.sqlite")
from app import app
from db import Session
from seed import initialize

client = TestClient(app)
headers = {"Content-Type": "application/vnd.api+json"}


class ApiTests(unittest.TestCase):
    def test_metadata(self):
        spec = client.get("/jsonapi.json").json()
        response = client.get("/ui/admin/admin.yaml")
        self.assertEqual(response.text, Path("reference/admin.yaml").read_text())
        for name, resource in yaml.safe_load(response.text)["resources"].items():
            path = f"/api/{name}"
            self.assertIn(path, spec["paths"])
            row = client.get(path).json()["data"][0]
            self.assertEqual(resource["type"], row["type"])
            self.assertEqual({a["name"] for a in resource["attributes"]}, set(row["attributes"]))
            for rel in resource["tab_groups"]:
                self.assertIn(path + "/{object_id}/" + rel["name"], spec["paths"])

    def test_query(self):
        initialize()
        for index, name in enumerate(["Pen", "Notebook"]):
            result = client.get("/api/Product", params={"page[offset]": index,
                                "page[limit]": 1, "sort": "-name"}).json()
            self.assertEqual(result["meta"]["count"], 2)
            self.assertEqual([r["attributes"]["name"] for r in result["data"]], [name])
        result = client.get("/api/Product", params={"filter[name]": "Pen"}).json()
        self.assertEqual(result["meta"]["count"], 1)

    def test_relationships(self):
        result = client.get("/api/Order/1?include=customer,lines.product").json()
        self.assertEqual(result["data"]["attributes"]["total_cents"], 1100)
        self.assertEqual({r["type"] for r in result["included"]}, {"OrderLine", "Customer", "Product"})
        self.assertEqual(len(client.get("/api/Order/1/lines").json()["data"]), 2)

    def test_relationship_pages(self):
        path = "/api/Order/1/lines"
        first = client.get(path, params={"page[limit]": 1}).json()
        self.assertEqual(first["meta"]["count"], 2)
        self.assertIn(path, first["links"]["next"])
        last = client.get(first["links"]["next"]).json()
        self.assertNotEqual(first["data"][0]["id"], last["data"][0]["id"])
        self.assertNotIn("next", last["links"])

    def test_independent_requests(self):
        def read(i):
            return client.get(f"/api/Product/{i}").json()["data"]["id"]
        ids = [1, 2] * 8
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(list(pool.map(read, ids)), list(map(str, ids)))

    def test_commit_failure(self):
        payload = {"type": "Product", "attributes": {"name": "Rejected", "price_cents": 10}}
        with patch.object(Session, "commit", side_effect=HTTPException(409, "Commit rejected")):
            result = client.post("/api/Product", headers=headers, json={"data": payload})
        self.assertEqual(result.status_code, 409)
        self.assertEqual(result.json()["errors"][0]["detail"], "Commit rejected")
        self.assertEqual(client.get("/api/Product?filter[name]=Rejected").json()["data"], [])

    def test_crud(self):
        path = "/api/Customer"
        payload = {"type": "Customer", "attributes": {"name": "Lin", "email": "lin@example.org"}}
        result = client.post(path, headers=headers, json={"data": payload})
        self.assertEqual(result.status_code, 201, result.text)
        key = result.json()["data"]["id"]
        path += "/" + key
        patch = {"type": "Customer", "id": key, "attributes": {"name": "Linda"}}
        self.assertEqual(client.patch(path, headers=headers, json={"data": patch}).status_code, 200)
        self.assertEqual(client.get(path).json()["data"]["attributes"]["name"], "Linda")
        self.assertIn(client.delete(path).status_code, (200, 204))
        missing = client.get(path)
        self.assertEqual(missing.status_code, 404)
        self.assertTrue(missing.json()["errors"])
