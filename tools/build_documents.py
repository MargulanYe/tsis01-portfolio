#!/usr/bin/env python3
"""Build TSIS report PDFs from repository evidence without inventing outcomes.

Usage: python3 tools/build_documents.py [--root PATH]
Requires ReportLab and Pillow. No network access or website build is required.
"""
from __future__ import annotations

import argparse
import html
import io
import json
import os
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image as PILImage
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, KeepTogether, LongTable, PageBreak, Paragraph, SimpleDocTemplate,
    Spacer, TableStyle,
)

rl_config.invariant = 1
PAGE_W, PAGE_H = A4
MARGIN = 47
CONTENT_W = PAGE_W - 2 * MARGIN
NAVY = colors.HexColor('#13223d')
BLUE = colors.HexColor('#2853a8')
MUTED = colors.HexColor('#566071')
LIGHT = colors.HexColor('#f1f4f8')
BORDER = colors.HexColor('#d3dae3')


def register_fonts() -> None:
    roots = [Path('/usr/share/fonts/truetype/dejavu'), Path('/usr/local/share/fonts')]
    families = {
        'DejaVu': 'DejaVuSans.ttf', 'DejaVu-Bold': 'DejaVuSans-Bold.ttf',
        'DejaVu-Oblique': 'DejaVuSans-Oblique.ttf',
        'DejaVu-BoldOblique': 'DejaVuSans-BoldOblique.ttf',
        'DejaVuMono': 'DejaVuSansMono.ttf',
    }
    for name, file in families.items():
        path = next((root / file for root in roots if (root / file).exists()), None)
        if path is None:
            raise RuntimeError(f'Required Unicode font not found: {file}')
        pdfmetrics.registerFont(TTFont(name, str(path)))
    pdfmetrics.registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold',
                                 italic='DejaVu-Oblique', boldItalic='DejaVu-BoldOblique')


def make_styles() -> dict[str, ParagraphStyle]:
    styles = {
        'body': ParagraphStyle('Body', fontName='DejaVu', fontSize=9.3,
                               leading=13.6, spaceAfter=7, textColor=NAVY,
                               splitLongWords=True, allowWidows=0, allowOrphans=0),
        'small': ParagraphStyle('Small', fontName='DejaVu', fontSize=8,
                                leading=11.5, spaceAfter=6, textColor=MUTED,
                                splitLongWords=True),
        'title': ParagraphStyle('Title', fontName='DejaVu-Bold', fontSize=25,
                                leading=31, spaceAfter=14, textColor=NAVY),
        'subtitle': ParagraphStyle('Subtitle', fontName='DejaVu', fontSize=12,
                                   leading=17, spaceAfter=12, textColor=MUTED),
        'h1': ParagraphStyle('H1', fontName='DejaVu-Bold', fontSize=15.5,
                             leading=20, spaceBefore=14, spaceAfter=9,
                             textColor=NAVY, keepWithNext=True),
        'h2': ParagraphStyle('H2', fontName='DejaVu-Bold', fontSize=12,
                             leading=16, spaceBefore=11, spaceAfter=7,
                             textColor=NAVY, keepWithNext=True),
        'h3': ParagraphStyle('H3', fontName='DejaVu-Bold', fontSize=10,
                             leading=14, spaceBefore=8, spaceAfter=5,
                             textColor=NAVY, keepWithNext=True),
        'table': ParagraphStyle('Cell', fontName='DejaVu', fontSize=7.7,
                                leading=10.6, spaceAfter=0, textColor=NAVY,
                                splitLongWords=True),
        'table_head': ParagraphStyle('CellHead', fontName='DejaVu-Bold', fontSize=7.7,
                                     leading=10.7, spaceAfter=0, textColor=colors.white,
                                     splitLongWords=True),
        'literal': ParagraphStyle('Literal', fontName='DejaVuMono', fontSize=7.6,
                                  leading=10.7, spaceAfter=2, textColor=NAVY,
                                  splitLongWords=True),
        'evidence': ParagraphStyle('Evidence', fontName='DejaVu', fontSize=8.6,
                                   leading=12.1, spaceAfter=3, textColor=NAVY,
                                   splitLongWords=True, allowWidows=0, allowOrphans=0),
        'caption': ParagraphStyle('Caption', fontName='DejaVu', fontSize=8,
                                  leading=11, spaceBefore=6, spaceAfter=12,
                                  textColor=MUTED),
    }
    return styles


def plain(value: Any, default: str = 'Not recorded') -> str:
    if value is None or value == '':
        return default
    if isinstance(value, bool):
        return 'Yes' if value else 'No'
    if isinstance(value, (list, tuple)):
        return '; '.join(plain(v, '') for v in value) or default
    if isinstance(value, dict):
        preferred = [value.get(k) for k in ('status', 'name', 'date', 'notes', 'summary') if value.get(k)]
        return '; '.join(plain(v, '') for v in preferred) if preferred else '; '.join(
            f'{k}: {plain(v, "")}' for k, v in value.items())
    return str(value)


def esc(text: Any) -> str:
    return html.escape(str(text), quote=False)


def inline(text: str) -> str:
    """Small Markdown subset, always XML-escape source text first."""
    text = esc(text)
    text = re.sub(r'`([^`]+)`', r'<font name="DejaVuMono">\1</font>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<i>\1</i>', text)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',
                  lambda m: f'<link href="{html.escape(html.unescape(m.group(2)), quote=True)}" color="#2853a8">{m.group(1)}</link>', text)
    return text


def p(text: str, styles: dict, kind: str = 'body') -> Paragraph:
    return Paragraph(inline(text), styles[kind])


def load_json(path: Path, fallback: Any) -> Any:
    if not path.exists():
        return fallback
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError(f'Invalid evidence file {path}: {error}') from error


def table(rows: list[list[Any]], styles: dict, widths: list[float] | None = None) -> LongTable:
    if not rows:
        rows = [['Record', 'Status'], ['No data', 'Not recorded']]
    n = max(len(row) for row in rows)
    rows = [row + [''] * (n - len(row)) for row in rows]
    if widths is None:
        header = [str(x).lower() for x in rows[0]]
        weights = []
        for i, key in enumerate(header):
            lengths = [len(str(row[i])) for row in rows[1:]] or [20]
            avg = sum(lengths) / len(lengths)
            if key in ('id', 'test id', 'backlog id', 'criterion', 'ac'):
                w = 0.52
            elif key in ('priority', 'iteration'):
                w = 0.57
            elif key in ('status', 'result', 'baseline status', 'actual status'):
                w = 0.95
            elif 'requirement' in key or 'description' in key or 'observ' in key or 'trade' in key:
                w = 2.6
            elif 'test' in key or 'traceability' in key:
                w = 1.1
            else:
                w = max(.9, min(2.4, .7 + avg / 55))
            weights.append(w)
        widths = [CONTENT_W * w / sum(weights) for w in weights]
    formatted = [[Paragraph(inline(plain(cell, '')), styles['table_head' if ri == 0 else 'table'])
                  for cell in row] for ri, row in enumerate(rows)]
    item = LongTable(formatted, colWidths=widths, repeatRows=1, hAlign='LEFT',
                     splitByRow=1, spaceBefore=5, spaceAfter=12)
    item.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, LIGHT]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LINEBELOW', (0, 0), (-1, 0), .6, NAVY),
        ('LINEBELOW', (0, 1), (-1, -1), .25, BORDER),
    ]))
    return item


def literal(text: str, styles: dict, kind: str = 'literal') -> list:
    """Preserve all original lines and characters; only visual wrapping is added."""
    out = []
    for line in str(text).split('\n'):
        if not line:
            out.append(Spacer(1, 5))
            continue
        leading = len(line) - len(line.lstrip(' '))
        safe = '&#160;' * leading + esc(line[leading:])
        out.append(Paragraph(safe, styles[kind]))
    return out


def recorded_value(value: Any, styles: dict) -> list:
    """Render every recorded string literally, including strings inside arrays.

    Container labels are document furniture, not edits to the recorded text.
    This avoids serializing line breaks as visible JSON escape sequences.
    """
    if isinstance(value, str):
        return literal(value, styles, 'evidence')
    if isinstance(value, list):
        out = []
        for index, item in enumerate(value, 1):
            out.append(p(f'Recorded item {index}', styles, 'small'))
            out.extend(recorded_value(item, styles))
        return out
    if isinstance(value, dict):
        out = []
        for key, item in value.items():
            out.append(p(f'Recorded field: {key}', styles, 'small'))
            out.extend(recorded_value(item, styles))
        return out
    return literal(json.dumps(value, ensure_ascii=False), styles, 'evidence')


def markdown(text: str, styles: dict, drop_first_title: bool = False) -> list:
    lines = text.splitlines()
    out, i, first_heading = [], 0, True
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith('```'):
            i += 1
            code = []
            while i < len(lines) and not lines[i].startswith('```'):
                code.append(lines[i]); i += 1
            out.extend(literal('\n'.join(code), styles))
            out.append(Spacer(1, 7)); i += 1
            continue
        if line.lstrip().startswith('|'):
            data = []
            while i < len(lines) and lines[i].lstrip().startswith('|'):
                row = [x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{2,}:?', x or '-') for x in row):
                    data.append(row)
                i += 1
            if data:
                out.append(table(data, styles))
            continue
        match = re.match(r'^(#{1,6})\s+(.+)', line)
        if match:
            level, title = len(match[1]), match[2]
            if not (first_heading and level == 1 and drop_first_title):
                out.append(p(title, styles, 'h2' if level <= 2 else 'h3'))
            first_heading = False
            i += 1
            continue
        if re.match(r'^\s*[-*]\s+', line) or re.match(r'^\s*\d+\.\s+', line):
            label = re.sub(r'^\s*(?:[-*]|\d+\.)\s+', '', line)
            out.append(Paragraph(inline(label), styles['body'], bulletText='-'))
            i += 1
            continue
        para = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(
                r'^(?:#{1,6}\s|\s*\||```|\s*[-*]\s|\s*\d+\.\s)', lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append(p(' '.join(para), styles))
    return out


def add_file(story: list, root: Path, relative: str, styles: dict,
             missing: str | None = None, drop_first_title: bool = True) -> None:
    file = root / relative
    if file.exists():
        story.append(p(f'Source: {relative}', styles, 'small'))
        story.extend(markdown(file.read_text(encoding='utf-8'), styles, drop_first_title))
    else:
        story.append(p(missing or f'{relative} was not present at generation. No corresponding outcome is claimed.', styles))


def heading(story: list, title: str, styles: dict, new_page: bool = True) -> None:
    if new_page:
        story.append(PageBreak())
    story.append(p(title, styles, 'h1'))


def image_parts(path: Path, max_width: float = CONTENT_W, max_height: float = 585,
                split_tall: bool = False) -> list[Image]:
    im = PILImage.open(path).convert('RGB')
    pieces = [im]
    if split_tall and im.height / im.width > 1.2:
        count = min(4, max(2, int(im.height / im.width) + 1))
        band = (im.height + count - 1) // count
        pieces = [im.crop((0, max(0, k * band - (20 if k else 0)), im.width,
                           min(im.height, (k + 1) * band))) for k in range(count)]
    out = []
    for piece in pieces:
        data = io.BytesIO(); piece.save(data, format='PNG'); data.seek(0)
        scale = min(max_width / piece.width, max_height / piece.height)
        item = Image(data, width=piece.width * scale, height=piece.height * scale)
        item.hAlign = 'CENTER'; out.append(item)
    return out


def figure(story: list, root: Path, relative: str, caption: str, styles: dict,
           split_tall: bool = False) -> None:
    path = root / relative
    if not path.exists():
        story.append(p(f'Image not available: {relative}.', styles, 'small'))
        return
    pieces = image_parts(path, split_tall=split_tall)
    for number, item in enumerate(pieces, 1):
        suffix = f' (panel {number}/{len(pieces)})' if len(pieces) > 1 else ''
        cap = Paragraph(esc(caption + suffix + '. Source: ' + relative), styles['caption'])
        story.append(KeepTogether([item, cap]))


def normalize_tests(data: Any) -> list[dict]:
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        items = data.get('tests', data.get('results', data.get('checks', [])))
        if isinstance(items, dict):
            items = [{'id': key, **(value if isinstance(value, dict) else {'status': value})}
                     for key, value in items.items()]
    else:
        items = []
    out = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            item = {'name': plain(item)}
        row = dict(item)
        row['id'] = plain(item.get('id', item.get('test_id')), f'Unidentified-{index + 1}')
        status = plain(item.get('status', item.get('result')), 'NOT RUN').upper().replace('_', ' ')
        row['status'] = {'PASSED': 'PASS', 'FAILED': 'FAIL', 'NOTRUN': 'NOT RUN',
                         'N/A': 'NOT APPLICABLE', 'SKIP': 'NOT RUN', 'SKIPPED': 'NOT RUN'}.get(status, status)
        row['name'] = plain(item.get('name', item.get('title', item.get('description'))), row['id'])
        row['observed'] = plain(item.get('observed', item.get('actual', item.get('details', item.get('notes')))), 'No observation recorded')
        row['evidence'] = item.get('evidence', item.get('artifacts', []))
        out.append(row)
    return out


def ac_map(root: Path) -> dict[str, dict]:
    criteria = {}
    for relative in ('docs/requirements.md', 'docs/requirements-addendum.md'):
        path = root / relative
        if not path.exists():
            continue
        text = path.read_text(encoding='utf-8')
        for match in re.finditer(r'^-\s+\*\*(AC-\d+):\*\*\s*(.+)$', text, re.M):
            ac, description = match.groups()
            tests = list(dict.fromkeys(re.findall(r'\bT\d{2,3}\b', description)))
            criteria[ac] = {'description': description, 'tests': tests, 'source': relative}
    return dict(sorted(criteria.items(), key=lambda x: int(x[0].split('-')[-1])))


def combined_status(statuses: list[str]) -> str:
    if not statuses:
        return 'NOT RUN'
    for priority in ('FAIL', 'BLOCKED', 'NOT RUN', 'PARTIAL', 'PENDING'):
        if any(priority in item for item in statuses):
            return priority
    return 'PASS' if all(item == 'PASS' for item in statuses) else 'REVIEW REQUIRED'


def get_traceability(root: Path, results: Any, tests: list[dict]) -> list[list[str]]:
    mapping = ac_map(root)
    test_index = {t['id']: t for t in tests}
    explicit = results.get('traceability', []) if isinstance(results, dict) else []
    explicit_index = {}
    if isinstance(explicit, dict):
        explicit = [{'criterion': k, **(v if isinstance(v, dict) else {'status': v})} for k, v in explicit.items()]
    for item in explicit:
        if isinstance(item, dict):
            key = item.get('criterion', item.get('ac', item.get('acceptance_criterion')))
            if key:
                explicit_index[str(key)] = item
    rows = [['AC', 'Mapped tests', 'Recorded status', 'Evidence scope / outstanding condition']]
    for ac, info in mapping.items():
        entry = explicit_index.get(ac, {})
        ids = entry.get('tests', entry.get('test_ids', info['tests']))
        if isinstance(ids, str):
            ids = re.findall(r'\bT\d{2,3}\b', ids)
        ids = list(ids)
        for test in tests:
            refs = test.get('acceptance_criteria', test.get('criteria', test.get('ac', [])))
            if isinstance(refs, str):
                refs = re.findall(r'AC-\d+', refs)
            if ac in refs and test['id'] not in ids:
                ids.append(test['id'])
        status = plain(entry.get('status'), '').upper() or combined_status(
            [test_index[t]['status'] if t in test_index else 'NOT RUN' for t in ids])
        notes = plain(entry.get('notes', entry.get('scope')), '')
        if not notes:
            notes = ('Status aggregates the listed evidence records; a plan alone does not pass. '
                     'Review each test observation for the exercised scope.')
        absent = [t for t in ids if t not in test_index]
        if absent:
            status = 'NOT RUN' if status == 'PASS' else status
            notes += ' Missing execution record: ' + ', '.join(absent) + '.'
        rows.append([ac, ', '.join(ids) or 'No test mapping found', status, notes])
    return rows


def footer(label: str):
    def draw(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(BORDER); canvas.setLineWidth(.45)
        canvas.line(MARGIN, 35, PAGE_W - MARGIN, 35)
        canvas.setFont('DejaVu', 7)
        canvas.setFillColor(MUTED)
        canvas.drawString(MARGIN, 23, 'Software Engineering TSIS #01   ' + label)
        canvas.drawRightString(PAGE_W - MARGIN, 23, str(doc.page))
        canvas.restoreState()
    return draw


def build_pdf(path: Path, story: list, title: str, author: str, label: str) -> None:
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=MARGIN, leftMargin=MARGIN,
                            topMargin=45, bottomMargin=49, title=title, author=author,
                            subject='Software Engineering TSIS #01 project evidence',
                            pageCompression=1, allowSplitting=1)
    doc.build(story, onFirstPage=footer(label), onLaterPages=footer(label))


def build_report(root: Path, styles: dict, release: dict, results: Any,
                 tests: list[dict], exchanges: list[dict], generated: str) -> None:
    hosted = load_json(root / 'docs/testing/hosted-results.json', {})
    if not isinstance(hosted, dict):
        raise RuntimeError('docs/testing/hosted-results.json must be an object')
    owner = plain(release.get('author_name', release.get('owner_name')), 'Owner identity pending confirmation')
    story = [Spacer(1, 25), p('Personal portfolio', styles, 'title'),
             p('Engineering report', styles, 'title'),
             p('Software Engineering TSIS #01', styles, 'subtitle'),
             p(owner, styles, 'body'), p('Report snapshot: ' + generated, styles, 'small')]
    counts = Counter(t['status'] for t in tests)
    summary = ', '.join(f'{count} {status}' for status, count in sorted(counts.items())) or 'Consolidated results not supplied; see underlying check snapshots'
    status = plain(release.get('status'), 'Preparation in progress; no release record supplied')
    story.append(table([
        ['Release field', 'Recorded value'],
        ['Current status', status],
        ['Public HTTPS URL', plain(release.get('public_url'), 'Not recorded; hosted launch is unverified')],
        ['Deployed source commit', plain(release.get('final_commit', release.get('commit')), 'Not recorded')],
        ['Published website tag', plain(release.get('release_tag', release.get('archive')), 'Not recorded')],
        ['Launch date', plain(release.get('launch_date'), 'Not recorded; report generation is not launch')],
        ['Release record updated', plain(release.get('generated_at'))],
        ['Consolidated test records', summary],
        ['Recorded AI exchanges', str(len(exchanges)) + ' current-session exchanges'],
    ], styles, [120, CONTENT_W - 120]))
    story.append(p('Readiness is based on evidence, not document existence. Original plans, observed results and unresolved external actions are distinguished throughout this report.', styles))
    story.append(p('Primary source: supplied Lesson #14 - Software Engineering - TSIS #01 PDF, pp. 6-35, 43-54. Its stated deadline is 6 December 2026 at 23:59:59; no timezone is specified in the source.', styles, 'small'))

    heading(story, '1. Project and evidence model', styles)
    add_file(story, root, 'docs/report-narrative.md', styles)

    heading(story, '2. Requirements and Agile baseline', styles)
    story.append(p('This chapter preserves the initial planning state. Later changes appear in the addendum below; current execution results appear in Chapter 6. Initial NOT RUN and PENDING labels are not current test outcomes.', styles))
    add_file(story, root, 'docs/requirements.md', styles)
    story.append(p('Requirements amendment', styles, 'h2'))
    add_file(story, root, 'docs/requirements-addendum.md', styles)

    heading(story, '3. Content, ownership and ethics', styles)
    add_file(story, root, 'docs/content/content-inventory.md', styles)
    add_file(story, root, 'docs/content/schema.md', styles)

    heading(story, '4. Design and architecture', styles)
    story.append(p('The design baseline describes intended behaviour. Source and test records determine which parts were actually implemented. Diagram files remain editable in the source package.', styles))
    add_file(story, root, 'docs/design/architecture.md', styles)
    story.append(p('Desktop wireframe', styles, 'h2'))
    figure(story, root, 'docs/design/wireframe-desktop.png', 'Original desktop wireframe; design evidence, not a deployed screenshot', styles, True)
    story.append(p('Mobile wireframe', styles, 'h2'))
    figure(story, root, 'docs/design/wireframe-mobile.png', 'Original mobile wireframe; design evidence, not a deployed screenshot', styles, True)
    for stem, label in [('sitemap', 'Sitemap'), ('sequence', 'Language-switching sequence'), ('component', 'UML component model')]:
        story.append(p(label, styles, 'h2'))
        candidate = next((f'docs/design/{stem}{suffix}' for suffix in ('.png', '-rendered.png')
                          if (root / f'docs/design/{stem}{suffix}').exists()), None)
        if candidate:
            figure(story, root, candidate, label + ' rendered from the design record', styles)
        else:
            story.append(p('No rendered diagram was supplied. The complete editable diagram source is preserved below; this report does not imply that a renderer validated it.', styles, 'small'))
        source = root / 'docs/design' / (stem + ('.puml' if stem == 'component' else '.mmd'))
        if source.exists():
            story.extend(literal(source.read_text(encoding='utf-8'), styles))
        else:
            story.append(p('Diagram source is missing.', styles))

    heading(story, '5. Implementation, iterations and review', styles)
    add_file(story, root, 'docs/iterations.md', styles,
             'No execution history was supplied. Two planned iterations in the baseline do not establish that two iterations occurred.')
    story.append(p('Verified agent-review decisions', styles, 'h2'))
    add_file(story, root, 'docs/review-decisions.md', styles,
             'No verified review-decision log was supplied. The required accepted, corrected and rejected suggestions are not claimed as complete.')
    story.append(p('Repository and first usable output', styles, 'h2'))
    story.append(table([
        ['Evidence', 'Recorded reference'],
        ['Initial usable-output commit', plain(release.get('initial_commit', release.get('initial_usable_commit')))],
        ['Initial usable-output snapshot', plain(release.get('initial_output_archive', release.get('initial_snapshot')))],
        ['Deployed source commit', plain(release.get('final_commit', release.get('commit')))],
        ['Source repository', plain(release.get('source_repository_url'), 'Not recorded')],
        ['Original Git history', plain(release.get('history_bundle', release.get('source_archive')))],
        ['Source preparation tag', plain(release.get('repository_source_tag'), 'Not recorded')],
    ], styles, [150, CONTENT_W - 150]))

    heading(story, '6. Observed tests and acceptance traceability', styles)
    story.append(p('Source: docs/testing/results.json. Only statuses supplied by execution records are reported as observed results. A missing test remains NOT RUN. A passing subset does not automatically satisfy a broader deployment, owner-review or human-testing criterion.', styles))
    if isinstance(results, dict):
        story.append(p('Execution environment: ' + plain(results.get('environment', results.get('environments'))), styles, 'small'))
        story.append(p('Execution timestamp: ' + plain(results.get('generated_at', results.get('timestamp'))), styles, 'small'))
    story.append(p('Consolidated observed results: ' + summary, styles))
    if tests:
        rows = [['ID', 'Test and method', 'Result', 'Observed outcome and evidence']]
        for test in tests:
            method = plain(test.get('method', test.get('steps')), '')
            title = test['name'] + ('; ' + method if method else '')
            evidence = plain(test['evidence'], '')
            observation = test['observed'] + (' Evidence: ' + evidence if evidence else '')
            for key, label in [('initial_status', 'Initial status'), ('final_status', 'Final status'),
                               ('correction', 'Correction'), ('retest', 'Retest'), ('retest_observed', 'Retest observation')]:
                if key in test:
                    observation += ' ' + label + ': ' + plain(test[key]) + '.'
            rows.append([test['id'], title, test['status'], observation])
        story.append(table(rows, styles, [38, 132, 65, CONTENT_W - 235]))
    else:
        story.append(p('No consolidated execution table was available. Preliminary source records, if supplied below, remain separately labeled. Planned tests are not counted as executed.', styles))
    preliminary = []
    for relative in ('docs/testing/static-results.json', 'docs/testing/static-final.json', 'docs/testing/browser-initial.json', 'docs/testing/browser-final.json', 'docs/testing/hosted-results.json'):
        record_path = root / relative
        if not record_path.exists():
            continue
        record = load_json(record_path, {})
        entries = normalize_tests(record)
        outcomes = Counter(item['status'] for item in entries)
        stage = plain(record.get('phase', record.get('scope', record.get('environment'))), 'Hosted public-site check record' if 'hosted-results' in relative else 'Recorded check snapshot') if isinstance(record, dict) else 'Recorded check snapshot'
        timestamp = plain(record.get('checked_at', record.get('observedAt', record.get('observed_utc_timestamp', record.get('timestamp'))))) if isinstance(record, dict) else 'Not recorded'
        preliminary.append([relative, stage, ', '.join(f'{count} {status}' for status, count in sorted(outcomes.items())), timestamp])
    if preliminary:
        story.append(p('Underlying check snapshots', styles, 'h2'))
        story.append(p('These source snapshots preserve earlier or narrower observations. They are not added to the consolidated test count and do not replace final retests. A static check does not establish browser, hosted or human behaviour.', styles, 'small'))
        story.append(table([['Source', 'Recorded scope / stage', 'Outcomes', 'Observed timestamp']] + preliminary,
                           styles, [129, 173, 78, CONTENT_W - 380]))
    if isinstance(results, dict):
        for key, title in [('defects', 'Observed defects and corrections'), ('retests', 'Recorded retests')]:
            records = results.get(key, [])
            if isinstance(records, dict):
                records = [{'id': k, **(v if isinstance(v, dict) else {'observed': v})} for k, v in records.items()]
            if records:
                story.append(p(title, styles, 'h2'))
                rows = [['ID', 'Finding / test', 'Correction / observation', 'Status and evidence']]
                for record in records:
                    if not isinstance(record, dict):
                        rows.append(['', plain(record), '', 'Recorded as supplied'])
                        continue
                    rows.append([
                        plain(record.get('id', record.get('test_id')), ''),
                        plain(record.get('finding', record.get('summary', record.get('name', record.get('description'))))),
                        plain(record.get('correction', record.get('fix', record.get('observed', record.get('actual'))))),
                        plain(record.get('status', record.get('result'))) + '; ' + plain(record.get('evidence', record.get('retest')), ''),
                    ])
                story.append(table(rows, styles, [38, 140, 176, CONTENT_W - 354]))
    story.append(p('Acceptance-criterion traceability', styles, 'h2'))
    story.append(table(get_traceability(root, results, tests), styles, [48, 69, 77, CONTENT_W - 194]))
    for relative in ('docs/testing/initial-review.md', 'docs/testing/test-notes.md', 'docs/testing/defects.md', 'docs/testing/manual-test.md'):
        if (root / relative).exists():
            add_file(story, root, relative, styles, drop_first_title=False)
    screenshot_dir = root / 'docs/testing/screenshots'
    screenshots = sorted(path for path in screenshot_dir.glob('*')
                         if path.is_file() and path.suffix.lower() in ('.png', '.jpg', '.jpeg'))
    hosted_screenshots = []
    for relative in hosted.get('screenshots', []):
        if not isinstance(relative, str): continue
        path = (root / relative).resolve()
        try:
            path.relative_to(root)
        except ValueError:
            continue
        if path.is_file() and path.suffix.lower() in ('.png', '.jpg', '.jpeg'):
            hosted_screenshots.append(path)
            if path not in screenshots: screenshots.append(path)
    if screenshots:
        story.append(p('Selected observed interface evidence', styles, 'h2'))
        story.append(p('The screenshots below establish visible states only. Their filenames identify the source artifacts; infer no unrecorded browser or hosting result from an image alone.', styles, 'small'))
        initial = [shot for shot in screenshots if any(x in shot.stem.lower() for x in ('initial', 'prototype', 'before')) and shot not in hosted_screenshots]
        final = [shot for shot in screenshots if any(x in shot.stem.lower() for x in ('final', 'release', 'after')) and shot not in initial and shot not in hosted_screenshots]
        other = [shot for shot in screenshots if shot not in initial and shot not in final and shot not in hosted_screenshots]
        selected = (initial[:1] + final[:2] + hosted_screenshots[:3] + other[:4])[:6]
        for shot in selected:
            stage = ('Hosted-site evidence' if shot in hosted_screenshots else
                     'Initial-stage interface evidence' if shot in initial else
                     'Final-stage interface evidence' if shot in final else 'Interface evidence')
            figure(story, root, str(shot.relative_to(root)), stage + ': ' + shot.stem, styles, True)
    else:
        story.append(p('No test screenshots were supplied at generation.', styles, 'small'))

    heading(story, '7. Deployment and current release status', styles)
    add_file(story, root, 'docs/deployment.md', styles,
             'Deployment guidance and a hosted verification record were not supplied. InfinityFree HTTPS launch remains unverified.')
    story.append(p('Current external-action evidence', styles, 'h2'))
    hosted_summary = release.get('hosted_checks')
    if not hosted_summary and hosted:
        hosted_summary = ('Source: docs/testing/hosted-results.json; recorded status: '+plain(hosted.get('status'))+
                          '; URL: '+plain(hosted.get('public_url'))+'; checked at: '+plain(hosted.get('checked_at'))+
                          '. Individual observed checks and their limits appear in Chapter 6.')
    story.append(table([
        ['Required action', 'Recorded evidence / status'],
        ['Owner identity and public content confirmed', plain(release.get('owner_confirmed'), 'Not recorded; pending')],
        ['Owner translation review', plain(release.get('owner_translation_review'), 'Not recorded; pending')],
        ['Independent person usability test', plain(release.get('human_test'), 'Not recorded; pending')],
        ['Teacher supervision checkpoints', plain(release.get('teacher_checkpoints'), 'No teacher approvals recorded')],
        ['Hosted public checks', plain(hosted_summary, 'No verified hosted-check record supplied')],
    ], styles, [170, CONTENT_W - 170]))
    blockers = release.get('blockers', [])
    if blockers:
        story.append(p('Outstanding actions', styles, 'h2'))
        for item in blockers:
            story.append(Paragraph(esc(plain(item)), styles['body'], bulletText='-'))
    elif not release:
        story.append(p('The release record is missing. Resolve actual content, review, testing and deployment evidence before describing this submission as complete.', styles))
    else:
        story.append(p('No blockers were listed in the supplied release record. This absence is not independent proof that every requirement passed; assess the evidence above.', styles))

    heading(story, '8. Reflection draft', styles, new_page=False)
    reflection = root / 'docs/reflection-draft.md'
    if reflection.exists():
        text = reflection.read_text(encoding='utf-8')
        body = text.split('\n\n', 2)[-1]
        word_count = len(body.split())
        story.append(p(f'Reflection body: {word_count} words. Owner review remains pending unless separately documented. This is an AI-assisted project reflection, not an invented account of personal experience.', styles, 'small'))
        story.extend(markdown(text, styles, True))
    else:
        story.append(p('No reflection draft supplied.', styles))

    heading(story, '9. References and submission map', styles)
    if (root / 'docs/submission-without-zip.md').exists():
        add_file(story, root, 'docs/submission-without-zip.md', styles)
    add_file(story, root, 'docs/references.md', styles,
             'Primary reference: supplied Lesson #14 - Software Engineering - TSIS #01 PDF. Requirements: pp. 18-19; ethics: pp. 20-21; design: pp. 22-23; implementation: pp. 24-25; localization: pp. 26-27; tests: pp. 28-29; AI workflow: pp. 30-31; launch/reflection: pp. 32-33; submission: pp. 43-44; checkpoints: p. 48; deadline: p. 52.')
    story.append(table([
        ['Deliverable', 'Purpose'],
        ['01_Report.pdf', 'Requirements, design, traceability, actual tests/review, launch status and reflection.'],
        ['02_Source repository link', 'Public GitHub URL in the email body; complete source, README, editable diagrams, evidence, history bundle and licensing. No ZIP attachment.'],
        ['03_AI_Evidence.pdf', 'Exact recorded prompts, additional instructions and complete final responses with provenance.'],
        ['04_Demo.txt', 'Actual public HTTPS URL, final commit and known limitations; no personal or hosting passwords.'],
    ], styles, [155, CONTENT_W - 155]))
    story.append(p('The assignment asks for email submission to kibo.kz.contact.01@gmail.com, with subject “Software Engineering - TSIS #01 - Your Surname & Name” (p. 51). It expressly excludes z.aldamuratov@kbtu.kz, including CC (p. 53). This report does not establish that any email has been sent.', styles, 'small'))
    build_pdf(root / 'output/01_Report.pdf', story, 'TSIS 01 - Engineering report', owner, 'Engineering report')


def exchange_value(exchange: dict, keys: tuple[str, ...], default: Any = '') -> Any:
    for key in keys:
        if key in exchange:
            return exchange[key]
    return default


def build_ai_evidence(root: Path, styles: dict, release: dict,
                      exchanges: list[dict], generated: str) -> None:
    owner = plain(release.get('author_name', release.get('owner_name')), 'Owner identity pending confirmation')
    story = [Spacer(1, 25), p('AI workflow evidence', styles, 'title'),
             p('Exact recorded exchanges', styles, 'subtitle'),
             p('Software Engineering TSIS #01', styles),
             p(owner, styles), p('Document snapshot: ' + generated, styles, 'small')]
    story.append(p('Provenance and transcript scope', styles, 'h1'))
    story.append(p('This document preserves actual current-session prompts sent by the coordinating ChatGPT assistant to collaborating agents and the complete final responses recorded in the corresponding JSON files. These exchanges are assistant-orchestrated, not historical student-authored conversations. The source files are retained in docs/evidence/.', styles))
    story.append(p('The record includes the task prompts, recorded additional instructions and complete final responses. It does not reproduce hidden internal reasoning, internal tool traces, unrecorded intermediate messages or the entire ChatGPT session. Files referenced by a response are separately available in the linked source repository; a response that describes a file is not a verbatim copy of that file.', styles))
    story.append(p('Text below is presented literally. Line wrapping and pagination are added for legibility; spelling, language, punctuation, Markdown markers and response wording are not rewritten. Tool and model labels are copied as recorded and are not independently inferred.', styles))
    story.append(p('Exact initiating user request', styles, 'h2'))
    story.extend(literal('Мне нужно сделать все\nСделай', styles, 'evidence'))
    owner_input = load_json(root / 'docs/content/owner-supplied-facts.json', {})
    if isinstance(owner_input, dict) and owner_input.get('exact_user_answer'):
        story.append(p('Additional owner input, recorded separately from the AI exchanges', styles, 'h2'))
        story.append(p('Source: docs/content/owner-supplied-facts.json. This is owner-supplied content and is not counted as an agent exchange.', styles, 'small'))
        if owner_input.get('question'):
            story.append(p('Exact content question', styles, 'h3'))
            story.extend(literal(owner_input['question'], styles, 'evidence'))
        story.append(p('Exact owner answer', styles, 'h3'))
        story.extend(literal(owner_input['exact_user_answer'], styles, 'evidence'))
        if owner_input.get('exact_infinityfree_answer'):
            story.append(p('Recorded hosting-account answer', styles, 'h3'))
            story.extend(literal(owner_input['exact_infinityfree_answer'], styles, 'evidence'))
            story.append(p('This is the preserved answer at its original point in the conversation. Later account creation or deployment is recorded separately in the current release and hosted-test records.', styles, 'small'))
    story.append(p(f'Available exchange records: {len(exchanges)}. The assignment requires at least six meaningful exchanges covering the workflow. A count alone does not establish stage coverage or student review.', styles))
    if len(exchanges) < 6:
        story.append(p('At generation, fewer than six exchange records were available. No missing exchange has been invented or duplicated to satisfy the count.', styles))
    rows = [['Exchange', 'Stage', 'Tool / model', 'Recorded timestamp']]
    for exchange in exchanges:
        rows.append([plain(exchange.get('exchange_id', exchange.get('id')), exchange['_file']),
                     plain(exchange.get('stage')), plain(exchange.get('tool')) + '; ' + plain(exchange.get('model')),
                     plain(exchange.get('observed_utc_timestamp', exchange.get('recorded_at_utc', exchange.get('timestamp', exchange.get('date')))))])
    if exchanges:
        story.append(table(rows, styles, [65, 68, 224, CONTENT_W - 357]))
    for index, exchange in enumerate(exchanges, 1):
        heading(story, f'Exchange {index}: ' + plain(exchange.get('stage'), 'Recorded task'), styles)
        story.append(p('Source record: ' + exchange['_file'], styles, 'small'))
        for label, key in [('Exchange ID', 'exchange_id'), ('Tool', 'tool'), ('Model', 'model'), ('Provenance', 'provenance')]:
            if key in exchange:
                story.append(p(label + ': ' + plain(exchange[key]), styles, 'small'))
        timestamp = exchange.get('observed_utc_timestamp', exchange.get('recorded_at_utc', exchange.get('timestamp', exchange.get('date'))))
        story.append(p('Recorded timestamp: ' + plain(timestamp), styles, 'small'))
        story.append(p('Exact task prompt', styles, 'h2'))
        prompt = exchange_value(exchange, ('task_prompt', 'prompt', 'request', 'initial_prompt'),
                                'No exact prompt field was supplied in this record.')
        story.extend(recorded_value(prompt, styles))
        additional = exchange_value(exchange, ('additional_instructions', 'additional_messages', 'follow_up_instructions'))
        if additional:
            story.append(p('Recorded additional instructions', styles, 'h2'))
            story.extend(recorded_value(additional, styles))
        if exchange.get('additional_context'):
            story.append(p('Additional recorded context (agent note)', styles, 'h2'))
            story.append(p('This recorded agent context is separate from the original user or task prompt.', styles, 'small'))
            story.extend(recorded_value(exchange['additional_context'], styles))
        story.append(p('Complete recorded final response', styles, 'h2'))
        response = exchange_value(exchange, ('response', 'full_response', 'final_response', 'final_answer', 'answer'),
                                  'No final response field was supplied in this record.')
        story.extend(recorded_value(response, styles))
        if exchange.get('follow_up_addenda'):
            story.append(p('Subsequent recorded addenda', styles, 'h2'))
            story.append(p('These later records are separate from the original final response above.', styles, 'small'))
            story.extend(recorded_value(exchange['follow_up_addenda'], styles))
        files = exchange.get('created_files', exchange.get('files'))
        if files:
            story.append(p('Referenced created files', styles, 'h3'))
            story.append(p(plain(files), styles, 'small'))
        evaluation = exchange.get('evaluation')
        if evaluation:
            story.append(p('Recorded evaluation', styles, 'h3'))
            story.extend(literal(plain(evaluation), styles, 'evidence'))
    heading(story, 'Evaluation, decisions and verification', styles)
    story.append(p('The following project decision record evaluates suggestions and verification. It is not inserted into the exact responses above. An agent or coordinating-assistant evaluation does not establish that the student personally reviewed it.', styles))
    add_file(story, root, 'docs/review-decisions.md', styles,
             'No review-decision document was supplied. Required accepted, corrected and rejected suggestions remain unverified.')
    story.append(p('First usable output and final source', styles, 'h2'))
    story.append(table([
        ['Evidence', 'Recorded reference'],
        ['Initial source commit', plain(release.get('initial_commit', release.get('initial_usable_commit')))],
        ['Initial usable snapshot', plain(release.get('initial_output_archive', release.get('initial_snapshot')))],
        ['Deployed source commit', plain(release.get('final_commit', release.get('commit')))],
        ['Source repository', plain(release.get('source_repository_url'), 'Not recorded')],
        ['Original Git history', plain(release.get('history_bundle', release.get('source_archive')))],
        ['Source preparation tag', plain(release.get('repository_source_tag'), 'Not recorded')],
    ], styles, [150, CONTENT_W - 150]))
    story.append(p('Verification sources are the repository documents, source files, execution records and release references named in the report. Do not infer a test, a human review, a teacher checkpoint or publication from the existence of this transcript.', styles))
    build_pdf(root / 'output/03_AI_Evidence.pdf', story, 'TSIS 01 - AI workflow evidence', owner, 'AI workflow evidence')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--snapshot-time', help='Explicit UTC/ISO snapshot time for a reproducible build; defaults to current UTC')
    args = parser.parse_args()
    root = args.root.resolve()
    (root / 'output').mkdir(parents=True, exist_ok=True)
    register_fonts()
    styles = make_styles()
    release = load_json(root / 'docs/release.json', {})
    if not isinstance(release, dict):
        raise RuntimeError('docs/release.json must be an object')
    results = load_json(root / 'docs/testing/results.json', {})
    tests = normalize_tests(results)
    exchanges = []
    for path in sorted((root / 'docs/evidence').glob('exchange-*.json')):
        record = load_json(path, {})
        if not isinstance(record, dict):
            raise RuntimeError(f'Exchange record must be an object: {path}')
        record['_file'] = str(path.relative_to(root))
        exchanges.append(record)
    generated = args.snapshot_time or datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
    # Stable PDF metadata for a supplied snapshot, without a fictitious fixed year.
    try:
        stamp = datetime.fromisoformat(generated.replace(' UTC', '+00:00').replace('Z', '+00:00'))
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
    except ValueError:
        stamp = datetime.now(timezone.utc)
    os.environ['SOURCE_DATE_EPOCH'] = str(int(stamp.timestamp()))
    build_report(root, styles, release, results, tests, exchanges, generated)
    build_ai_evidence(root, styles, release, exchanges, generated)
    print(f'Built 01_Report.pdf and 03_AI_Evidence.pdf; {len(tests)} test records; {len(exchanges)} exchange records.')


if __name__ == '__main__':
    main()
