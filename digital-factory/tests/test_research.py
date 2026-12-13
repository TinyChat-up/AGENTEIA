"""Pruebas deterministas sin red. Todos los repositorios aquí son sintéticos."""

import copy
import csv
import datetime as dt
import io
import json
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import research

FIXTURE = json.loads((Path(__file__).parent / "fixtures/github_synthetic.json").read_text(encoding="utf-8"))
NOW = dt.datetime(2026, 12, 13, 12, 0, tzinfo=dt.timezone.utc)
CONFIG = {"schema_version": 1, "queries": [{"label": "Prueba sintética", "q": "topic:example"}],
          "per_query": 5, "max_candidates": 20, "inactive_days": 730, "timeout_seconds": 10, "max_retries": 1}


def response(payload, status=200, headers=None):
    return research.Response(status, headers or {}, json.dumps(payload).encode("utf-8"))


def synthetic_client(items=None, licenses=None):
    items = copy.deepcopy(items if items is not None else [FIXTURE["repository"]])
    calls = []

    def transport(url, headers, timeout):
        calls.append(url)
        if urllib.parse.urlsplit(url).path == "/search/repositories":
            return response({"items": items, "total_count": len(items), "incomplete_results": False})
        name = urllib.parse.urlsplit(url).path[len("/repos/"):-len("/license")]
        info = copy.deepcopy((licenses or {}).get(name, FIXTURE["license"]))
        if info is None:
            return response({}, 404)
        if info.get("html_url") == FIXTURE["license"]["html_url"]:
            info["html_url"] = "https://github.com/" + name + "/blob/main/LICENSE"
        return response(info)

    return research.GitHubClient(transport=transport, sleeper=lambda _: None), calls


class ResearchTests(unittest.TestCase):
    def test_hard_limits_public_only_and_transport_destination(self):
        self.assertTrue(FIXTURE["synthetic"])
        for field, value in (("per_query", 11), ("max_candidates", 31), ("timeout_seconds", 11), ("max_retries", 2)):
            with self.subTest(field=field), self.assertRaises(research.ResearchError):
                research.validate_config(dict(CONFIG, **{field: value}))
        for queries in ([CONFIG["queries"][0]] * 9, [{"label": "Privado", "q": "is:private"}]):
            with self.assertRaises(research.ResearchError):
                research.validate_config(dict(CONFIG, queries=queries))
        for url in ("http://api.github.com/x", "https://api.github.com.evil.example/x", "https://u@api.github.com/x",
                    "https://api.github.com/%2e%2e/x", "https://github.com/x"):
            with self.subTest(url=url), self.assertRaises(research.ResearchError):
                research.GitHubClient(transport=lambda *args: self.fail("No debe contactar otro destino")).get_json(url)
        with self.assertRaises(research.ResearchError):
            research.ApiRedirectHandler().redirect_request(urllib.request.Request("https://api.github.com/x"),
                                                           None, 302, "", {}, "https://evil.example/x")

    def test_rate_limit_retry_is_bounded_and_nonfinite_header_safe(self):
        waits = []
        replies = [response({}, 429, {"Retry-After": "2"}), response({"ok": True})]
        client = research.GitHubClient(transport=lambda *args: replies.pop(0), sleeper=waits.append)
        self.assertEqual(client.get_json("https://api.github.com/rate_limit"), {"ok": True})
        self.assertEqual((waits, client.request_count), ([2], 2))
        for delay in ("60", "NaN", "inf", "invalid"):
            waits = []
            client = research.GitHubClient(transport=lambda *args: response({}, 429, {"Retry-After": delay}), sleeper=waits.append)
            with tempfile.TemporaryDirectory() as directory:
                status = research.run_scan(CONFIG, directory, client=client, instant=NOW)
                self.assertEqual((status["status"], status["reason_code"]), ("blocked", "rate_limit"))
                self.assertEqual((waits, client.request_count), ([], 1))
                self.assertEqual(status["retry_after_seconds"], 60)
                self.assertFalse((Path(directory) / research.LATEST_FILES[0]).exists())

    def test_rejects_missing_license_archive_inactivity_and_unknown_license(self):
        items = []
        for name in ("no-license", "archived", "inactive", "copyleft", "invalid-license"):
            item = dict(FIXTURE["repository"], full_name="example-owner/" + name)
            if name == "archived":
                item["archived"] = True
            if name == "inactive":
                item["pushed_at"] = "2020-01-01T00:00:00Z"
            items.append(item)
        licenses = {"example-owner/no-license": None,
                    "example-owner/copyleft": dict(FIXTURE["license"], license={"spdx_id": "GPL-3.0"}),
                    "example-owner/invalid-license": dict(FIXTURE["license"], content="not base64!")}
        client, calls = synthetic_client(items, licenses)
        report = research.scan(CONFIG, client, NOW)
        self.assertEqual(len(report["candidates"]), 0)
        self.assertEqual(len(report["rejected"]), 5)
        self.assertFalse(any("/archived/license" in url or "/inactive/license" in url for url in calls))
        self.assertTrue(all(record["reasons"] for record in report["rejected"]))
        self.assertEqual(report["business_state"], {"offers": [], "revenue": [], "integrations": []})

    def test_deduplication_deterministic_ranking_and_honest_evidence(self):
        config = dict(CONFIG, queries=[{"label": "A", "q": "topic:a"}, {"label": "B", "q": "topic:b"}])
        items = [dict(FIXTURE["repository"], full_name="example-owner/zeta", language="Swift"),
                 dict(FIXTURE["repository"], full_name="example-owner/alpha", language="Swift")]
        client, calls = synthetic_client(items)
        report = research.scan(config, client, NOW)
        self.assertEqual([r["repository"] for r in report["candidates"]], ["example-owner/alpha", "example-owner/zeta"])
        self.assertEqual(report["repositories_inspected"], 2)
        self.assertEqual(len(calls), 4)
        for record in report["candidates"]:
            self.assertEqual(record["matched_queries"], ["A", "B"])
            self.assertEqual(len(record["evidence"]["metadata_search_urls"]), 2)
            self.assertFalse(record["evidence"]["metadata_followup_requested"])
            self.assertFalse(record["license"]["commercial_clearance"])
            self.assertFalse(record["evidence"]["demand_validated"])
            self.assertEqual(record["technical_priority"]["total"], 100)
        client2, _ = synthetic_client(items)
        self.assertEqual(report, research.scan(config, client2, NOW))
        client3, _ = synthetic_client(items)
        capped = research.scan(dict(config, max_candidates=1), client3, NOW)
        self.assertEqual(capped["repositories_inspected"], 1)

    def test_report_markup_urls_and_csv_formulas_are_safe(self):
        item = dict(FIXTURE["repository"], description="=SUM(1,2) <img src=x onerror=alert(1)> [clic](javascript:alert(1)) |")
        malicious_license = dict(FIXTURE["license"], html_url="https://github.com/example-owner/sample-tool/blob/main/LICENSE)[clic](javascript:evil)")
        client, _ = synthetic_client([item], {item["full_name"]: malicious_license})
        report = research.scan(CONFIG, client, NOW)
        rendered = research.render_markdown(report)
        self.assertNotIn("<img", rendered)
        self.assertNotIn("](javascript:", rendered)
        self.assertIsNone(report["candidates"][0]["license"]["html_url"])
        self.assertIn("https://api.github.com/repos/example-owner/sample-tool/license", rendered)
        row = list(csv.DictReader(io.StringIO(research.render_csv(report))))[0]
        self.assertTrue(row["description"].startswith("'=SUM"))
        self.assertEqual(row["demand_validated"], "false")

    def test_failed_or_stale_scan_keeps_successful_reports_and_no_secrets(self):
        secret = "TEST_SECRET_DO_NOT_LOG_928104"
        with tempfile.TemporaryDirectory() as directory:
            client, _ = synthetic_client()
            self.assertEqual(research.run_scan(CONFIG, directory, client=client, instant=NOW)["status"], "completed")
            old = {name: (Path(directory) / name).read_bytes() for name in research.LATEST_FILES}
            def unavailable(url, headers, timeout):
                self.assertEqual(headers.get("Authorization"), "Bearer " + secret)
                raise urllib.error.URLError(secret)
            offline = research.GitHubClient(token=secret, transport=unavailable, max_retries=0)
            status = research.run_scan(CONFIG, directory, client=offline, instant=NOW + dt.timedelta(hours=1))
            self.assertEqual(status["status"], "offline")
            self.assertTrue(status["previous_report_preserved"])
            for name, body in old.items():
                self.assertEqual((Path(directory) / name).read_bytes(), body)
            client, _ = synthetic_client()
            stale = research.run_scan(CONFIG, directory, client=client, instant=NOW - dt.timedelta(days=1))
            self.assertEqual(stale["reason_code"], "stale_scan_rejected")
            for name, body in old.items():
                self.assertEqual((Path(directory) / name).read_bytes(), body)
            for path in Path(directory).iterdir():
                self.assertNotIn(secret, path.read_text(encoding="utf-8-sig"))

    def test_partial_write_failure_rolls_back_previous_report(self):
        with tempfile.TemporaryDirectory() as directory:
            client, _ = synthetic_client()
            research.run_scan(CONFIG, directory, client=client, instant=NOW)
            old = {name: (Path(directory) / name).read_bytes() for name in research.LATEST_FILES}
            original = research.atomic_write
            failed = []
            def fail_once(path, body):
                if Path(path).name == research.LATEST_FILES[1] and not failed:
                    failed.append(True)
                    raise OSError("Simulación de disco no disponible")
                return original(path, body)
            client, _ = synthetic_client()
            with mock.patch.object(research, "atomic_write", side_effect=fail_once):
                status = research.run_scan(CONFIG, directory, client=client, instant=NOW + dt.timedelta(days=1))
            self.assertEqual(status["status"], "blocked")
            for name, body in old.items():
                self.assertEqual((Path(directory) / name).read_bytes(), body)
            self.assertFalse(list(Path(directory).glob(".research-*")))

    def test_server_retry_limit_and_missing_metrics_are_not_invented(self):
        waits = []
        client = research.GitHubClient(transport=lambda *args: response({}, 503), sleeper=waits.append)
        with self.assertRaises(research.ResearchError) as caught:
            client.get_json("https://api.github.com/search/repositories?q=synthetic")
        self.assertEqual((caught.exception.status, client.request_count, waits), ("offline", 2, [1]))
        item = dict(FIXTURE["repository"])
        for field in ("size", "stargazers_count", "language", "fork"):
            item.pop(field)
        client, _ = synthetic_client([item])
        record = research.scan(CONFIG, client, NOW)["candidates"][0]
        for field in ("size_kb", "stars_observed", "language", "fork"):
            self.assertIsNone(record[field])


if __name__ == "__main__":
    unittest.main()
