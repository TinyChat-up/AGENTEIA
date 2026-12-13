#!/usr/bin/env python3
"""Investigación pública de GitHub: metadatos y LICENSE, nunca código ejecutable.

Python 3.9+, biblioteca estándar. GITHUB_TOKEN es opcional; no se registra.
La puntuación es una prioridad técnica, no una previsión de demanda o ingresos.
"""

import argparse
import base64
import binascii
import csv
import datetime as dt
import hashlib
import html
import io
import json
import math
import os
import re
import ssl
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

VERSION = "1.0.0"
SCHEMA_VERSION = 1
API_ORIGIN = "https://api.github.com"
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
MAX_LICENSE_BYTES = 256 * 1024
PERMISSIVE_LICENSES = ("MIT", "BSD-2-Clause", "BSD-3-Clause", "Apache-2.0")
FULL_NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}\Z")
LATEST_FILES = ("research-latest.json", "research-latest.md", "research-latest.csv")
STATUS_FILE = "research-status.json"


def utc_now():
    return dt.datetime.now(dt.timezone.utc)


def utc_text(value):
    return value.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def parse_date(value):
    if not isinstance(value, str):
        return None
    try:
        result = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return result.astimezone(dt.timezone.utc) if result.tzinfo else None
    except ValueError:
        return None


def clean_text(value, limit=1000):
    if value is None:
        return None
    if not isinstance(value, str):
        return None
    return " ".join("".join(c for c in value if ord(c) >= 32 or c in "\n\t").split())[:limit]


def safe_url(value, hosts=("api.github.com",)):
    if not isinstance(value, str) or any(ord(c) < 33 for c in value) or any(c in value for c in "\\<>\"'`()[]{}|"):
        return False
    try:
        parsed = urllib.parse.urlsplit(value)
        decoded_path = urllib.parse.unquote(parsed.path)
        return (parsed.scheme == "https" and parsed.hostname in hosts and parsed.port in (None, 443)
                and parsed.username is None and parsed.password is None and not parsed.fragment
                and not any(ord(c) < 32 for c in decoded_path)
                and ".." not in decoded_path.split("/"))
    except (ValueError, TypeError):
        return False


def api_url(path):
    url = API_ORIGIN + path
    if not path.startswith("/") or not safe_url(url):
        raise ResearchError("blocked", "invalid_destination")
    return url


def valid_name(value):
    return isinstance(value, str) and FULL_NAME_RE.fullmatch(value) is not None and value.split("/")[1] not in (".", "..")


def integer(value, minimum=0):
    return value if type(value) is int and value >= minimum else None


class ResearchError(Exception):
    """Errores controlados: no contienen cuerpo remoto, credenciales ni excepciones crudas."""

    def __init__(self, status, code, http_status=None, retry_after_seconds=None):
        self.status = status
        self.code = code
        self.http_status = http_status
        self.retry_after_seconds = retry_after_seconds
        super().__init__(code)


@dataclass
class Response:
    status: int
    headers: dict
    body: bytes


class ApiRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        if not safe_url(new_url):
            raise ResearchError("blocked", "external_redirect_rejected", code)
        return super().redirect_request(request, fp, code, message, headers, new_url)


def http_transport(url, headers, timeout):
    """Transporte de producción. Solo HTTPS a api.github.com, incluidos redireccionamientos."""
    if not safe_url(url):
        raise ResearchError("blocked", "invalid_destination")
    opener = urllib.request.build_opener(ApiRedirectHandler(), urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with opener.open(request, timeout=timeout) as response:
            body = response.read(MAX_RESPONSE_BYTES + 1)
            if len(body) > MAX_RESPONSE_BYTES:
                raise ResearchError("blocked", "response_too_large")
            return Response(response.status, dict(response.headers.items()), body)
    except urllib.error.HTTPError as error:
        # No se leen ni registran mensajes remotos de error: podrían contener datos sensibles.
        result = Response(error.code, dict(error.headers.items()) if error.headers else {}, b"")
        error.close()
        return result


class GitHubClient:
    def __init__(self, token=None, timeout=10, max_retries=1, transport=None, sleeper=None, clock=None):
        if type(timeout) is not int or not 1 <= timeout <= 10 or type(max_retries) is not int or not 0 <= max_retries <= 1:
            raise ResearchError("blocked", "transport_limits")
        self._token = token
        self.timeout = timeout
        self.max_retries = max_retries
        self.transport = transport or http_transport
        self.sleep = sleeper or time.sleep
        self.clock = clock or time.time
        self.request_count = 0

    def _retry_delay(self, headers, status):
        retry = headers.get("retry-after")
        if retry is not None:
            try:
                delay = float(retry)
                return max(0, delay) if math.isfinite(delay) else 60
            except (TypeError, ValueError):
                return 60
        reset = headers.get("x-ratelimit-reset")
        if reset is not None:
            try:
                delay = float(reset) - self.clock()
                return max(0, delay) if math.isfinite(delay) else 60
            except (TypeError, ValueError):
                return 60
        return 60 if status in (403, 429) else 1

    def get_json(self, url, allow_404=False):
        if not safe_url(url):
            raise ResearchError("blocked", "invalid_destination")
        headers = {"User-Agent": "Alejandro-Digital-Factory-Research/" + VERSION,
                   "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
        if self._token:
            headers["Authorization"] = "Bearer " + self._token
        for attempt in range(self.max_retries + 1):
            self.request_count += 1
            try:
                response = self.transport(url, headers, self.timeout)
            except ResearchError:
                raise
            except (urllib.error.URLError, TimeoutError, OSError):
                if attempt < self.max_retries:
                    self.sleep(1)
                    continue
                raise ResearchError("offline", "network_unavailable")
            if len(response.body) > MAX_RESPONSE_BYTES:
                raise ResearchError("blocked", "response_too_large")
            lowered = {str(key).lower(): str(value) for key, value in response.headers.items()}
            if response.status == 200:
                try:
                    payload = json.loads(response.body.decode("utf-8"))
                except (UnicodeDecodeError, ValueError):
                    raise ResearchError("blocked", "invalid_api_json")
                if not isinstance(payload, dict):
                    raise ResearchError("blocked", "invalid_api_shape")
                return payload
            if response.status == 404 and allow_404:
                return None
            limited = response.status == 429 or (response.status == 403 and (
                lowered.get("x-ratelimit-remaining") == "0" or "retry-after" in lowered))
            if limited:
                delay = self._retry_delay(lowered, response.status)
                if attempt < self.max_retries and 0 <= delay <= 10:
                    self.sleep(delay)
                    continue
                raise ResearchError("blocked", "rate_limit", response.status, delay)
            if 500 <= response.status <= 599:
                if attempt < self.max_retries:
                    self.sleep(1)
                    continue
                raise ResearchError("offline", "github_unavailable", response.status)
            raise ResearchError("blocked", "github_http_error", response.status)
        raise ResearchError("blocked", "retry_limit")


def validate_config(value):
    allowed = {"schema_version", "queries", "per_query", "max_candidates", "inactive_days", "timeout_seconds", "max_retries"}
    if not isinstance(value, dict) or set(value) - allowed or type(value.get("schema_version")) is not int or value.get("schema_version") != 1:
        raise ResearchError("blocked", "invalid_config")
    queries = value.get("queries")
    if not isinstance(queries, list) or not 1 <= len(queries) <= 8:
        raise ResearchError("blocked", "query_limit")
    for query in queries:
        if not isinstance(query, dict) or set(query) != {"label", "q"}:
            raise ResearchError("blocked", "invalid_query")
        if not isinstance(query["label"], str) or not 1 <= len(query["label"]) <= 80:
            raise ResearchError("blocked", "invalid_query")
        if not isinstance(query["q"], str) or not 1 <= len(query["q"]) <= 250:
            raise ResearchError("blocked", "invalid_query")
        if any(ord(c) < 32 for c in query["q"] + query["label"]):
            raise ResearchError("blocked", "invalid_query")
        if re.search(r"(?:is|visibility):(?:private|internal)\b", query["q"], re.I):
            raise ResearchError("blocked", "public_repositories_only")
    limits = {"per_query": (1, 10, 5), "max_candidates": (1, 30, 20),
              "inactive_days": (90, 3650, 730), "timeout_seconds": (1, 10, 10), "max_retries": (0, 1, 1)}
    result = {"schema_version": 1, "queries": [dict(query) for query in queries]}
    for key, (minimum, maximum, default) in limits.items():
        number = value.get(key, default)
        if type(number) is not int or not minimum <= number <= maximum:
            raise ResearchError("blocked", "config_limit_" + key)
        result[key] = number
    return result


def read_config(path):
    try:
        return validate_config(json.loads(Path(path).read_text(encoding="utf-8")))
    except ResearchError:
        raise
    except (OSError, ValueError, UnicodeDecodeError):
        raise ResearchError("blocked", "config_unreadable")


def license_evidence(client, name):
    endpoint = api_url("/repos/" + name + "/license")
    payload = client.get_json(endpoint, allow_404=True)
    result = {"requested": True, "api_url": endpoint, "file_retrieved": False,
              "spdx_id": None, "html_url": None, "path": None, "sha256": None,
              "dependencies_reviewed": False, "assets_reviewed": False, "commercial_clearance": False}
    if payload is None:
        result["status"] = "not_found_or_not_available"
        return result
    license_meta = payload.get("license")
    spdx = clean_text(license_meta.get("spdx_id"), 80) if isinstance(license_meta, dict) else None
    result["spdx_id"] = spdx
    result["path"] = clean_text(payload.get("path"), 300)
    source_url = payload.get("html_url")
    if safe_url(source_url, ("github.com",)) and urllib.parse.urlsplit(source_url).path.lower().startswith("/" + name.lower() + "/blob/"):
        result["html_url"] = source_url
    content = payload.get("content")
    if payload.get("encoding") == "base64" and isinstance(content, str):
        try:
            decoded = base64.b64decode("".join(content.split()), validate=True)
            if decoded and len(decoded) <= MAX_LICENSE_BYTES:
                result["file_retrieved"] = True
                result["sha256"] = hashlib.sha256(decoded).hexdigest()
        except (ValueError, binascii.Error):
            pass
    result["status"] = "file_retrieved_pending_review" if result["file_retrieved"] else "metadata_only_pending_review"
    return result


def score_technical(record):
    days = record["days_since_push"]
    maintenance = 35 if days <= 90 else 25 if days <= 365 else 10
    language = record["language"]
    language_proxy = 20 if language in ("Swift", "Objective-C") else 15 if language in (
        "JavaScript", "TypeScript", "HTML", "CSS", "Dart") else 10 if language in ("C", "C++", "C#") else 5 if language else 0
    size = record["size_kb"]
    size_proxy = 5 if size is not None and size <= 20000 else 2 if size is not None and size <= 100000 else 0
    parts = {"license_signal": 40, "maintenance_signal": maintenance,
             "language_adaptation_proxy": language_proxy, "size_adaptation_proxy": size_proxy}
    return {"total": sum(parts.values()), "maximum": 100, "components": parts,
            "label": "Prioridad técnica; demanda no validada",
            "limitation": "No se ha compilado, auditado ni medido el esfuerzo real de adaptación."}


def analyze_repository(item, client, config, instant, matched_queries, metadata_urls):
    name = item["full_name"]
    endpoint = api_url("/repos/" + name)
    pushed = parse_date(item.get("pushed_at"))
    days = (instant - pushed).days if pushed is not None else None
    record = {
        "repository": name, "repository_url": "https://github.com/" + name,
        "description": clean_text(item.get("description"), 600), "language": clean_text(item.get("language"), 40),
        "size_kb": integer(item.get("size")), "stars_observed": integer(item.get("stargazers_count")),
        "pushed_at_utc": utc_text(pushed) if pushed else None, "days_since_push": days,
        "archived": item.get("archived") if type(item.get("archived")) is bool else None,
        "disabled": item.get("disabled") if type(item.get("disabled")) is bool else None,
        "fork": item.get("fork") if type(item.get("fork")) is bool else None, "matched_queries": matched_queries,
        "observed_at_utc": utc_text(instant), "status": "rejected", "reasons": [],
        "license": {"requested": False, "dependencies_reviewed": False, "assets_reviewed": False, "commercial_clearance": False},
        "evidence": {"metadata_source": "GitHub REST repository search", "metadata_search_urls": metadata_urls,
                     "metadata_followup_url": endpoint, "metadata_followup_requested": False,
                     "repository_url_constructed_from_validated_full_name": True,
                     "code_cloned": False, "code_executed": False, "demand_validated": False},
        "technical_priority": None,
    }
    if record["archived"]:
        record["reasons"].append("Repositorio archivado.")
    elif record["archived"] is None:
        record["reasons"].append("No hay un estado de archivado verificable.")
    if record["disabled"]:
        record["reasons"].append("Repositorio deshabilitado.")
    if days is None:
        record["reasons"].append("No hay una fecha de push verificable.")
    elif days < -1:
        record["reasons"].append("La fecha de push está en el futuro; requiere revisión.")
    elif days > config["inactive_days"]:
        record["reasons"].append("Sin push observado durante más de {} días; se descarta por inactividad, no por una declaración del autor.".format(config["inactive_days"]))
    if record["reasons"]:
        return record
    record["license"] = license_evidence(client, name)
    license_info = record["license"]
    if not license_info["file_retrieved"]:
        record["reasons"].append("No se pudo recuperar el archivo de licencia; requiere revisión manual.")
    if license_info["spdx_id"] not in PERMISSIVE_LICENSES:
        record["reasons"].append("Licencia no identificada entre MIT, BSD-2/3 y Apache-2.0; fuera de esta primera criba.")
    if not record["reasons"]:
        record["status"] = "candidate_pending_review"
        record["technical_priority"] = score_technical(record)
        record["reasons"].append("Candidato técnico. Pendiente revisar licencia completa, dependencias, recursos, marcas y adaptación.")
    return record


def scan(config, client, instant=None):
    config = validate_config(config)
    instant = instant or utc_now()
    selected = {}
    searches = []
    skipped = {"invalid_metadata": 0, "non_public": 0, "candidate_limit": 0}
    for query in config["queries"]:
        executed_query = query["q"] + " is:public"
        endpoint = api_url("/search/repositories?" + urllib.parse.urlencode({
            "q": executed_query, "sort": "updated", "order": "desc", "per_page": config["per_query"], "page": 1}))
        payload = client.get_json(endpoint)
        items = payload.get("items")
        if not isinstance(items, list):
            raise ResearchError("blocked", "invalid_search_response")
        items = items[:config["per_query"]]
        searches.append({"label": query["label"], "query": executed_query, "api_url": endpoint,
                         "observed_at_utc": utc_text(instant), "items_returned": len(items),
                         "total_count": integer(payload.get("total_count")),
                         "incomplete_results": payload.get("incomplete_results") is True})
        for item in items:
            if not isinstance(item, dict) or not valid_name(item.get("full_name")):
                skipped["invalid_metadata"] += 1
                continue
            if item.get("private") is True or item.get("visibility") not in (None, "public"):
                skipped["non_public"] += 1
                continue
            key = item["full_name"].casefold()
            if key in selected:
                if query["label"] not in selected[key]["queries"]:
                    selected[key]["queries"].append(query["label"])
                if endpoint not in selected[key]["metadata_urls"]:
                    selected[key]["metadata_urls"].append(endpoint)
            elif len(selected) < config["max_candidates"]:
                selected[key] = {"item": item, "queries": [query["label"]], "metadata_urls": [endpoint]}
            else:
                skipped["candidate_limit"] += 1
    records = [analyze_repository(value["item"], client, config, instant, value["queries"], value["metadata_urls"]) for value in selected.values()]
    candidates = sorted((r for r in records if r["status"] == "candidate_pending_review"),
                        key=lambda r: (-r["technical_priority"]["total"], r["repository"].casefold()))
    rejected = sorted((r for r in records if r["status"] == "rejected"), key=lambda r: r["repository"].casefold())
    return {
        "schema_version": SCHEMA_VERSION, "scanner_version": VERSION, "status": "completed",
        "generated_at_utc": utc_text(instant), "synthetic_data": False,
        "scope": "Criba limitada a las consultas y primera página configuradas; no es un inventario exhaustivo de GitHub.",
        "methodology": {
            "score_label": "Prioridad técnica; demanda no validada", "score_maximum": 100,
            "score_weights": {"license": 40, "maintenance": 35, "language_proxy": 20, "size_proxy": 5},
            "score_rule": "Licencia detectada y archivo recuperado: 40. Push ≤90d:35, ≤365d:25, resto activo:10. Swift/Objective-C:20; JS/TS/HTML/CSS/Dart:15; C/C++/C#:10; otro:5; sin dato:0. Tamaño ≤20.000KB:5, ≤100.000KB:2, resto/sin dato:0.",
            "inactive_after_days": config["inactive_days"], "permissive_license_candidates": list(PERMISSIVE_LICENSES),
            "commercial_rights_guaranteed": False, "dependencies_reviewed": False, "assets_reviewed": False,
            "market_research_performed": False, "applications_compiled": False,
        },
        "query_results": searches, "repositories_inspected": len(records), "skipped": skipped,
        "requests_made": client.request_count, "candidates": candidates, "rejected": rejected,
        "business_state": {"offers": [], "revenue": [], "integrations": []},
    }


def md_text(value):
    value = "Sin dato" if value is None else str(value)
    value = html.escape(value, quote=True)
    return re.sub(r"([\\`*_{}\[\]()#+.!|>~-])", r"\\\1", value).replace("\n", " ")


def csv_text(value):
    text = "" if value is None else " ".join(str(value).split())
    if text.lstrip().startswith(("=", "+", "-", "@")):
        text = "'" + text
    return text


def render_markdown(report):
    lines = ["# Investigación técnica de repositorios públicos", "", "Fecha UTC: " + md_text(report["generated_at_utc"]), "",
             "**Prioridad técnica; demanda no validada.** No se ha clonado, ejecutado ni compilado código.", "",
             report["scope"], "", "## Candidatos pendientes de revisión", "",
             "| Repositorio | Prioridad técnica /100 | Licencia detectada | Último push UTC | Evidencia |",
             "|---|---:|---|---|---|"]
    for record in report["candidates"]:
        info = record["license"]
        license_url = info.get("html_url") or info["api_url"]
        lines.append("| [{}]({}) | {} | {} | {} | [LICENSE]({}) |".format(
            md_text(record["repository"]), record["repository_url"], record["technical_priority"]["total"],
            md_text(info["spdx_id"]), md_text(record["pushed_at_utc"]), license_url))
    if not report["candidates"]:
        lines.append("| No hay candidatos que superen esta criba | — | — | — | — |")
    lines += ["", "Un identificador MIT/BSD/Apache es una señal inicial: quedan pendientes el texto completo, dependencias, activos, marcas y obligaciones. No garantiza una licencia comercial de toda la aplicación.", "",
              "## Detalle y descartes", ""]
    for record in report["candidates"] + report["rejected"]:
        lines += ["### " + md_text(record["repository"]), "", md_text(record["description"]), "",
                  "Estado: " + md_text(record["status"]) + ". Lenguaje: " + md_text(record["language"]) + ". Tamaño observado (KB): " + md_text(record["size_kb"]) + ".", ""]
        lines += ["- " + md_text(reason) for reason in record["reasons"]]
        lines += ["", "Repositorio: " + record["repository_url"], ""]
    lines += ["## Consultas y límites", ""]
    for query in report["query_results"]:
        lines.append("- {}: {} · {} resultados leídos · incompleta según API: {}.".format(
            md_text(query["label"]), md_text(query["query"]), query["items_returned"], "sí" if query["incomplete_results"] else "no"))
    lines += ["", "No se han creado ofertas, ventas ni integraciones de negocio. La popularidad o la licencia no validan demanda.", ""]
    return "\n".join(lines)


def render_csv(report):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(["observed_at_utc", "repository", "repository_url", "status", "technical_priority", "demand_validated",
                     "license_spdx", "license_url", "license_file_retrieved", "dependencies_reviewed", "assets_reviewed",
                     "pushed_at_utc", "language", "size_kb", "description", "reasons"])
    for record in report["candidates"] + report["rejected"]:
        info = record["license"]
        writer.writerow([csv_text(value) for value in (
            record["observed_at_utc"], record["repository"], record["repository_url"], record["status"],
            record["technical_priority"]["total"] if record["technical_priority"] else None, "false",
            info.get("spdx_id"), info.get("html_url") or info.get("api_url"), info.get("file_retrieved", False),
            False, False, record["pushed_at_utc"], record["language"], record["size_kb"], record["description"], " | ".join(record["reasons"]))])
    return buffer.getvalue()


def atomic_write(path, data):
    path = Path(path)
    if path.is_symlink() or path.parent.is_symlink():
        raise ResearchError("blocked", "output_symlink_rejected")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=str(path.parent), prefix=".research-", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(str(temporary), str(path))
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def publish_reports(report, output):
    output = Path(output)
    for name in LATEST_FILES + (STATUS_FILE,):
        if (output / name).is_symlink() or output.is_symlink():
            raise ResearchError("blocked", "output_symlink_rejected")
    previous_json = output / LATEST_FILES[0]
    if previous_json.is_file():
        try:
            previous_date = parse_date(json.loads(previous_json.read_text(encoding="utf-8")).get("generated_at_utc"))
        except (ValueError, OSError, AttributeError):
            raise ResearchError("blocked", "previous_report_unreadable")
        current_date = parse_date(report["generated_at_utc"])
        if previous_date is not None and current_date is not None and previous_date > current_date:
            raise ResearchError("blocked", "stale_scan_rejected")
    contents = {
        LATEST_FILES[0]: (json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"),
        LATEST_FILES[1]: render_markdown(report).encode("utf-8"),
        LATEST_FILES[2]: render_csv(report).encode("utf-8-sig"),
    }
    hashes = {name: hashlib.sha256(content).hexdigest() for name, content in contents.items()}
    status = {"schema_version": 1, "status": "completed", "observed_at_utc": report["generated_at_utc"],
              "candidates": len(report["candidates"]), "rejected": len(report["rejected"]),
              "report_sha256": hashes, "business_actions_performed": False}
    contents[STATUS_FILE] = (json.dumps(status, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
    old = {name: (output / name).read_bytes() if (output / name).is_file() else None for name in contents}
    changed = []
    try:
        for name, body in contents.items():
            atomic_write(output / name, body)
            changed.append(name)
    except Exception:
        # Reponer cualquier archivo reemplazado si falla otra escritura de este lote.
        for name in reversed(changed):
            if old[name] is None:
                (output / name).unlink(missing_ok=True)
            else:
                atomic_write(output / name, old[name])
        raise
    return status


def run_scan(config, output, client=None, instant=None):
    instant = instant or utc_now()
    output = Path(output)
    try:
        config = validate_config(config)
        client = client or GitHubClient(token=os.environ.get("GITHUB_TOKEN") or None,
                                        timeout=config["timeout_seconds"], max_retries=config["max_retries"])
        report = scan(config, client, instant)
        return publish_reports(report, output)
    except Exception as error:
        controlled = error if isinstance(error, ResearchError) else ResearchError("blocked", "local_or_processing_error")
        status = {"schema_version": 1, "status": controlled.status, "observed_at_utc": utc_text(instant),
                  "reason_code": controlled.code, "http_status": controlled.http_status,
                  "retry_after_seconds": controlled.retry_after_seconds,
                  "previous_report_preserved": all((output / name).is_file() for name in LATEST_FILES),
                  "business_actions_performed": False}
        atomic_write(output / STATUS_FILE, (json.dumps(status, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))
        return status


def main(argv=None):
    parser = argparse.ArgumentParser(description="Criba técnica de repositorios públicos: no valida demanda ni comercialización.")
    commands = parser.add_subparsers(dest="command", required=True)
    scan_parser = commands.add_parser("scan")
    scan_parser.add_argument("--config", default="config/research.json")
    scan_parser.add_argument("--output", default="reports")
    args = parser.parse_args(argv)
    if sys.version_info < (3, 9):
        print("Se requiere Python 3.9 o posterior.", file=sys.stderr)
        return 2
    try:
        config = read_config(args.config)
        status = run_scan(config, args.output)
    except Exception as error:
        code = error.code if isinstance(error, ResearchError) else "local_error"
        print("Investigación bloqueada: " + code + ". No se registra el error remoto ni credenciales.", file=sys.stderr)
        return 2
    if status["status"] != "completed":
        print("Investigación {}: {}. No se publica un informe nuevo; el anterior, si existía, se conserva. Consulta research-status.json.".format(status["status"], status["reason_code"]))
        return 1
    print("Investigación completada: {} candidatos técnicos y {} descartes. Demanda no validada.".format(status["candidates"], status["rejected"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
