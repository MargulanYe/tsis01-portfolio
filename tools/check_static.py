#!/usr/bin/env python3
"""Bounded static checks for the TSIS portfolio; no network or third-party packages.

PASS applies only to the named static condition. Browser behavior, human
translation approval, HTTPS deployment and complete secret detection are outside
the authority of this script. Node is used only for JavaScript syntax and a
timeout-limited evaluation of this project's own content dictionary.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from urllib.parse import unquote, urlsplit


class Element:
    def __init__(self, tag, attrs, line, parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.line = line
        self.parent = parent
        self.children = []
        self.text_parts = []

    @property
    def text(self):
        return " ".join(self.text_parts).strip()


class Markup(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.stack = []
        self.doctype = False
        self.feed(text)

    def handle_decl(self, decl):
        if decl.lower() == "doctype html":
            self.doctype = True

    def handle_starttag(self, tag, attrs):
        parent = self.stack[-1] if self.stack else None
        element = Element(tag, attrs, self.getpos()[0], parent)
        self.elements.append(element)
        if parent:
            parent.children.append(element)
        if tag not in self.VOID:
            self.stack.append(element)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self.stack and self.stack[-1].tag == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        for element in self.stack:
            element.text_parts.append(data)

    def select(self, tag):
        return [element for element in self.elements if element.tag == tag]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path,
                        default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path,
                        help="JSON result path; defaults to docs/testing/static-results.json")
    args = parser.parse_args()
    root = args.root.resolve()
    site = root / "site"
    output = args.output or root / "docs/testing/static-results.json"
    node = shutil.which("node")
    all_files = sorted(p for p in site.rglob("*") if p.is_file()) if site.exists() else []
    texts = {}
    decode_errors = []
    for path in all_files:
        if path.suffix.lower() in {".html", ".css", ".js", ".svg", ".txt", ".json"} or path.name == ".htaccess":
            try:
                texts[path] = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                decode_errors.append(str(path.relative_to(root)))
    html = {path: Markup(text) for path, text in texts.items() if path.suffix == ".html"}
    index_path = site / "index.html"
    index = html.get(index_path)
    js_paths = sorted(path for path in texts if path.suffix == ".js")
    css_paths = sorted(path for path in texts if path.suffix == ".css")
    js = "\n".join(texts[p] for p in js_paths)
    css = "\n".join(texts[p] for p in css_paths)
    results = []
    content = None

    def add(test_id, name, status, evidence, maps):
        results.append({"id": test_id, "name": name, "status": status,
                        "evidence": evidence, "maps_to": maps})

    def checked(test_id, name, errors, success, maps):
        add(test_id, name, "FAIL" if errors else "PASS", errors or success, maps)

    required = ["site/index.html", "site/assets/styles.css", "site/assets/app.js", "site/assets/content.js"]
    missing = [name for name in required if not (root / name).is_file()]
    checked("S01", "Required static release files", missing,
            "All four required HTML/CSS/JS files exist.", ["T12", "AC-15"])

    replacements = [str(p.relative_to(root)) for p, value in texts.items() if "\ufffd" in value]
    checked("S02", "UTF-8 decoding and replacement-character scan",
            decode_errors + [f"Replacement character: {name}" for name in replacements],
            f"Decoded {len(texts)} source files as UTF-8; no replacement characters.", ["T03", "AC-06"])

    if not node:
        add("S03", "JavaScript syntax", "BLOCKED", "Node executable unavailable.", ["T11"])
    elif not js_paths:
        add("S03", "JavaScript syntax", "FAIL", "No JavaScript files found.", ["T11"])
    else:
        errors = []
        for path in js_paths:
            proc = subprocess.run([node, "--check", str(path)], capture_output=True, text=True, timeout=10)
            if proc.returncode:
                errors.append(f"{path.relative_to(root)}: {proc.stderr.strip()[:1200]}")
        checked("S03", "JavaScript syntax", errors,
                f"node --check passed for {len(js_paths)} JavaScript files.", ["T11"])

    content_path = site / "assets/content.js"
    if not node or not content_path.is_file():
        add("S04", "Own content dictionary evaluation", "BLOCKED", "Node or content.js unavailable.", ["T03"])
    else:
        runner = """const fs=require('fs'),vm=require('vm');
const scope={window:{}};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),scope,
 {timeout:1000,contextCodeGeneration:{strings:false,wasm:false}});
process.stdout.write(JSON.stringify(scope.window.PORTFOLIO_CONTENT));"""
        try:
            proc = subprocess.run([node, "-e", runner, str(content_path)], capture_output=True,
                                  text=True, timeout=5, check=True)
            content = json.loads(proc.stdout)
            required_keys = {"profile", "ui", "projects", "learning"}
            if not isinstance(content, dict) or not required_keys.issubset(content):
                raise ValueError("Missing expected top-level content properties")
            add("S04", "Own content dictionary evaluation", "PASS",
                "Loaded own dictionary in a timeout-limited Node VM with no browser/network objects.", ["T03"])
        except (subprocess.SubprocessError, ValueError, TypeError) as exc:
            add("S04", "Own content dictionary evaluation", "FAIL", str(exc)[:1200], ["T03"])

    if content is None:
        add("S05", "Translation key and artifact parity", "BLOCKED", "Dictionary did not load.", ["T03", "AC-06"])
        add("S06", "Declared translation key references", "BLOCKED", "Dictionary did not load.", ["T02", "AC-06"])
    else:
        errors = []
        ui = content.get("ui", {})
        expected_languages = {"ru", "kk", "en"}
        if set(ui) != expected_languages:
            errors.append(f"Expected ru/kk/en; got {sorted(ui)}")
        reference_keys = set(ui.get("ru", {}))
        for lang in sorted(expected_languages):
            values = ui.get(lang, {})
            if set(values) != reference_keys:
                errors.append(f"{lang}: dictionary key mismatch")
            empty = [key for key, val in values.items() if not isinstance(val, str) or not val.strip()]
            errors.extend(f"{lang}: empty or non-text key {key}" for key in empty)
        for group in ("projects", "learning"):
            for item in content.get(group, []):
                for field in ("title", "summary", "description"):
                    if field not in item:
                        continue
                    values = item[field]
                    if not isinstance(values, dict) or any(not values.get(lang) for lang in expected_languages):
                        errors.append(f"{group}/{item.get('id')}/{field}: incomplete languages")
        checked("S05", "Translation key and artifact parity", errors,
                f"{len(reference_keys)} nonempty matching UI keys per language; translated project/learning fields present. Meaning not certified.", ["T03", "AC-06"])
        references = []
        for path, page in html.items():
            for element in page.elements:
                for attr, value in element.attrs.items():
                    if attr.startswith("data-i18n") and value:
                        references.append((path, element.line, value))
        for path in js_paths:
            for match in re.finditer(r"\bt\(\s*['\"]([^'\"]+)['\"]\s*\)", texts[path]):
                references.append((path, texts[path][:match.start()].count("\n") + 1, match.group(1)))
        errors = [f"{p.relative_to(root)}:{line}: unknown UI key {key}" for p, line, key in references if key not in reference_keys]
        checked("S06", "Declared translation key references", errors,
                f"{len(references)} literal data-i18n/t() references resolve. Dynamic lookup coverage requires browser tests.", ["T02", "AC-06"])

    asset_errors = []
    runtime_external = []
    asset_count = 0

    def check_asset(raw, source):
        nonlocal asset_count
        if not raw or raw.startswith("data:") or raw.startswith("#"):
            return
        parsed = urlsplit(raw)
        if parsed.scheme or parsed.netloc:
            runtime_external.append(f"{source.relative_to(root)}: {raw}")
            return
        decoded_path = unquote(parsed.path)
        path = (site / decoded_path.lstrip("/")) if decoded_path.startswith("/") else source.parent / decoded_path
        path = path.resolve()
        asset_count += 1
        if site.resolve() not in [path, *path.parents]:
            asset_errors.append(f"{source.relative_to(root)}: asset escapes public directory: {raw}")
        elif not path.is_file():
            asset_errors.append(f"{source.relative_to(root)}: missing asset {raw}")

    for path, page in html.items():
        for el in page.elements:
            if el.tag in {"script", "img", "source", "video", "audio", "iframe"}:
                if el.attrs.get("src"):
                    check_asset(el.attrs["src"], path)
            if el.tag == "link" and set((el.attrs.get("rel") or "").split()) & {"stylesheet", "icon", "preload", "modulepreload", "preconnect", "dns-prefetch"}:
                check_asset(el.attrs.get("href"), path)
            if el.tag == "video" and el.attrs.get("poster"):
                check_asset(el.attrs["poster"], path)
    for path in css_paths:
        for match in re.finditer(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", texts[path]):
            check_asset(match.group(1).strip(), path)
        if re.search(r"@import\b", texts[path]):
            runtime_external.append(f"{path.relative_to(root)}: CSS @import requires separate dependency review")
    checked("S07", "Declared local runtime asset references", asset_errors,
            f"{asset_count} local asset references resolve within site/.", ["T12", "AC-15"])

    anchor_errors = []
    anchor_count = 0
    for path, page in html.items():
        ids = [e.attrs["id"] for e in page.elements if e.attrs.get("id")]
        duplicate = [name for name, count in collections.Counter(ids).items() if count > 1]
        anchor_errors.extend(f"{path.relative_to(root)}: duplicate ID {name}" for name in duplicate)
        for el in page.select("a"):
            href = el.attrs.get("href", "")
            if href.startswith("#"):
                anchor_count += 1
                target = unquote(href[1:])
                if not target or target not in ids:
                    anchor_errors.append(f"{path.relative_to(root)}:{el.line}: missing or dummy anchor {href}")
    checked("S08", "Same-document anchors and ID uniqueness", anchor_errors,
            f"{anchor_count} declared fragment links resolve; no duplicate IDs.", ["T01", "AC-02"])

    semantic_errors = []
    if index is None:
        semantic_errors.append("index.html unavailable or not UTF-8")
    else:
        if not index.doctype:
            semantic_errors.append("Missing HTML5 doctype")
        if len(index.select("main")) != 1:
            semantic_errors.append("Expected exactly one main landmark")
        if len(index.select("h1")) != 1:
            semantic_errors.append("Expected exactly one h1")
        for tag in ("header", "nav", "footer", "title"):
            if not index.select(tag):
                semantic_errors.append(f"Missing {tag}")
        if not index.select("html") or index.select("html")[0].attrs.get("lang") not in {"ru", "kk", "en"}:
            semantic_errors.append("Missing or unsupported initial document language")
        metas = index.select("meta")
        if not any((m.attrs.get("charset") or "").lower() == "utf-8" for m in metas):
            semantic_errors.append("Missing UTF-8 declaration")
        for name in ("description", "viewport"):
            if not any(m.attrs.get("name") == name and m.attrs.get("content") for m in metas):
                semantic_errors.append(f"Missing populated {name} metadata")
        if not index.select("title") or not index.select("title")[0].text:
            semantic_errors.append("Empty initial page title")
        skip_links = [e for e in index.select("a") if "skip" in (e.attrs.get("class", "") + e.attrs.get("id", ""))]
        if not skip_links:
            semantic_errors.append("No declared skip link")
        for el in skip_links:
            target = el.attrs.get("href", "").removeprefix("#")
            if not any(e.attrs.get("id") == target and e.tag == "main" for e in index.elements):
                semantic_errors.append(f"Skip link at line {el.line} does not target main")
    checked("S09", "Initial semantics and metadata", semantic_errors,
            "HTML5, supported lang, charset, title/description/viewport, landmarks, h1 and main-targeted skip link declared.", ["T01", "T06", "AC-01", "AC-10"])

    name_errors = []
    examined = 0
    for path, page in html.items():
        ids = {e.attrs["id"]: e for e in page.elements if e.attrs.get("id")}
        labels = {e.attrs.get("for"): e.text for e in page.select("label") if e.attrs.get("for")}
        for el in page.elements:
            if el.tag == "img" and "alt" not in el.attrs:
                name_errors.append(f"{path.relative_to(root)}:{el.line}: img missing alt")
            if el.tag not in {"button", "input", "textarea", "select"} or el.attrs.get("type") == "hidden":
                continue
            examined += 1
            refs = (el.attrs.get("aria-labelledby") or "").split()
            labelledby = bool(refs) and all(ref in ids and ids[ref].text for ref in refs)
            wrap = el.parent
            wrapped_label = False
            while wrap:
                if wrap.tag == "label" and wrap.text:
                    wrapped_label = True
                    break
                wrap = wrap.parent
            named = bool(el.attrs.get("aria-label") or labelledby or wrapped_label or labels.get(el.attrs.get("id")))
            if el.tag == "button":
                named = named or bool(el.text)
            if el.tag == "input" and el.attrs.get("type") in {"button", "submit", "reset"}:
                named = named or bool(el.attrs.get("value"))
            if not named:
                name_errors.append(f"{path.relative_to(root)}:{el.line}: {el.tag} lacks a static accessible name/label")
    checked("S10", "Declared control names and image alternatives", name_errors,
            f"{examined} static controls have text/label/ARIA names; declared images have alt. Rendered accessibility still needs browser inspection.", ["T06", "AC-10"])

    network_tokens = []
    for path in js_paths:
        for pattern in (r"\bfetch\s*\(", r"\bXMLHttpRequest\b", r"\bWebSocket\s*\(", r"\bsendBeacon\s*\("):
            if re.search(pattern, texts[path]):
                network_tokens.append(f"{path.relative_to(root)}: declared network API {pattern}")
    checked("S11", "No declared remote runtime dependencies or transport", runtime_external + network_tokens,
            "No remote scripts/styles/fonts/media, CSS imports or fetch/XHR/WebSocket/beacon calls declared. Runtime requests are a browser-test concern.", ["T11", "T12", "AC-12", "AC-15"])

    secret_errors = []
    for path in all_files:
        relative = path.relative_to(site)
        if any(part in {".git", "node_modules"} for part in relative.parts) or path.name.startswith(".env") or path.suffix in {".pem", ".key", ".pdf", ".zip", ".bundle"}:
            secret_errors.append(f"Forbidden deployment artifact: {path.relative_to(root)}")
        body = texts.get(path, "")
        signatures = {
            "private key block": r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
            "AWS access-key signature": r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
            "GitHub token signature": r"\b(?:ghp_|github_pat_)[A-Za-z0-9_]{30,}\b",
            "long API-key signature": r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b",
        }
        for label, pattern in signatures.items():
            if re.search(pattern, body):
                secret_errors.append(f"{path.relative_to(root)}: {label} (value withheld)")
    checked("S12", "Deployment artifacts and obvious-secret signatures", secret_errors,
            f"Scanned {len(all_files)} public files; no forbidden artifacts or selected secret signatures. Not an exhaustive secret audit.", ["T11"])

    payload = sum(p.stat().st_size for p in all_files)
    checked("S13", "Uncompressed public payload below 250 KB", [] if payload < 250000 else [f"{payload} bytes is not below 250000 bytes"],
            f"{payload} bytes across {len(all_files)} files (limit 250000 bytes).", ["T12", "AC-15"])

    if content is None:
        add("S14", "Configured public URL schemes", "BLOCKED", "Dictionary did not load.", ["T09", "AC-05", "AC-11"])
        add("S15", "Owner content and contact readiness", "BLOCKED", "Dictionary did not load.", ["T08", "T18", "AC-04", "AC-11"])
    else:
        profile = content.get("profile", {})
        configured = [("social link", item.get("url")) for item in profile.get("socials", [])]
        for item in content.get("projects", []):
            configured += [(f"project {item.get('id')} {key}", item.get(key)) for key in ("href", "sourceUrl")]
        url_errors = []
        for label, value in configured:
            if value is None:
                continue
            parsed = urlsplit(str(value))
            if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password or any(c.isspace() for c in str(value)):
                url_errors.append(f"{label}: not a noncredentialed HTTPS URL")
        email = profile.get("email")
        if email is not None and not re.fullmatch(r"[^\s@<>\r\n]+@[^\s@<>\r\n]+\.[^\s@<>\r\n]+", str(email)):
            url_errors.append("Profile email is malformed")
        checked("S14", "Configured public URL schemes", url_errors,
                f"{sum(value is not None for _, value in configured)} configured URLs use HTTPS; absent URLs are explicit. Email syntax checked when supplied; ownership is not verified.", ["T09", "AC-05", "AC-11"])
        unresolved = []
        if not profile.get("ownerConfirmed"):
            unresolved.append("Owner confirmation not recorded")
        name = profile.get("displayName", {})
        if not isinstance(name, dict) or any(not name.get(lang) for lang in ("ru", "kk", "en")):
            unresolved.append("Confirmed name/spelling absent in one or more languages")
        for field in ("university", "major", "school"):
            if not profile.get(field):
                unresolved.append(f"Required education field unresolved: {field}")
        if not email and not profile.get("socials"):
            unresolved.append("No public contact destination supplied")
        add("S15", "Owner content and contact readiness", "BLOCKED" if unresolved else "PASS",
            unresolved or "Required structural fields and ownerConfirmed flag present; human evidence must be reviewed separately.", ["T08", "T18", "AC-04", "AC-11"])

    sink_errors = []
    dangerous = {
        "innerHTML assignment": r"\.innerHTML\s*=",
        "outerHTML assignment": r"\.outerHTML\s*=",
        "HTML interpolation sink": r"\.insertAdjacentHTML\s*\(",
        "eval call": r"\beval\s*\(",
        "Function constructor": r"\bnew\s+Function\s*\(",
        "document.write": r"\bdocument\.write(?:ln)?\s*\(",
    }
    for path in js_paths:
        for label, pattern in dangerous.items():
            if re.search(pattern, texts[path]):
                sink_errors.append(f"{path.relative_to(root)}: {label}; requires manual safety review")
    for path, page in html.items():
        for el in page.elements:
            if any(name.startswith("on") for name in el.attrs):
                sink_errors.append(f"{path.relative_to(root)}:{el.line}: inline event attribute")
            for name in ("href", "src", "action"):
                value = el.attrs.get(name, "") or ""
                if re.match(r"\s*(?:javascript|vbscript):", value, re.I):
                    sink_errors.append(f"{path.relative_to(root)}:{el.line}: unsafe {name} scheme")
    checked("S16", "No declared HTML/code-evaluation sinks", sink_errors,
            "No selected HTML/eval sinks, inline event attributes or script URL schemes. Manual data-flow review remains required.", ["T11", "AC-18"])

    style_errors = []
    if "prefers-reduced-motion" not in css:
        style_errors.append("No reduced-motion media rule declared")
    if not re.search(r":focus(?:-visible)?\b", css):
        style_errors.append("No explicit focus styling declared")
    checked("S17", "Focus and reduced-motion declarations", style_errors,
            "Focus styling and a prefers-reduced-motion rule are present. Contrast, visibility and actual animation behavior require browser checks.", ["T07", "AC-10", "AC-13"])

    integration_errors = []
    if index is None:
        integration_errors.append("index.html unavailable")
    else:
        scripts = index.select("script")
        source_names = [(urlsplit(e.attrs.get("src", "")).path, e) for e in scripts]
        content_positions = [i for i, (src, _) in enumerate(source_names) if src.endswith("content.js")]
        app_positions = [i for i, (src, _) in enumerate(source_names) if src.endswith("app.js")]
        if not content_positions or not app_positions or min(content_positions) >= min(app_positions):
            integration_errors.append("content.js must be declared before app.js")
        for src, el in source_names:
            if src.endswith(("content.js", "app.js")) and "async" in el.attrs:
                integration_errors.append(f"{src}: async can break dictionary initialization order")
    checked("S18", "Dictionary and application script order", integration_errors,
            "content.js precedes app.js without async attributes.", ["T13", "AC-15"])

    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                                capture_output=True, text=True, timeout=5).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        commit = None
    totals = dict(collections.Counter(item["status"] for item in results))
    report = {
        "schema_version": 1,
        "observed_utc_timestamp": datetime.now(timezone.utc).isoformat(),
        "scope": "Static inspection of local source only; not dynamic, deployed, semantic-language, human-usability or complete security certification.",
        "command": "python3 tools/check_static.py",
        "source_root": str(root),
        "git_head_at_execution": commit,
        "python_version": sys.version.split()[0],
        "node": node,
        "public_payload_bytes": payload,
        "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in all_files},
        "results": results,
        "totals": totals,
        "static_failures": bool(totals.get("FAIL")),
        "release_complete": False,
        "release_note": "Static checks cannot establish public HTTPS launch, truthful owner approval, translated meaning or another person's test. See full release gates.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for item in results:
        print(f"{item['id']} {item['status']}: {item['name']}")
    print(json.dumps({"totals": totals, "bytes": payload, "result_file": str(output)}, ensure_ascii=False))
    return 1 if totals.get("FAIL") else 0


if __name__ == "__main__":
    raise SystemExit(main())
