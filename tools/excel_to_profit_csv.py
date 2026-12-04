"""Turns the owner's monthly project Excel (one sheet per month, exported from Numbers)
into the CSV that CuCo Office's Profit tab imports (Profit → Import from Excel).

    python tools/excel_to_profit_csv.py "Proyectos 2025-2026.xlsx" deliverables/private/cuco-proyectos-2026.csv 2026
    python tools/excel_to_profit_csv.py "Proyectos 2025-2026.xlsx" deliverables/private/cuco-proyectos-historia.csv 2023-2026

Reads column A (project), B/A section headers, the team columns and the billed / team cost columns.
Where the sheet has a header row ("IMPORTE TOTAL" / "IMPORTE A PAGAR", 2023–2025 sheets) the columns are found
from it; otherwise L "CUCO" (billed) and M "OUTSITE" (team cost). If a month has two sheets
(e.g. "AGOSTO 2024 - Tabla 1" and "- Tabla 1-1"), the bigger one is used.
One CSV row per project per month: month, client, project, service, team, billed, team cost.
The CSV holds confidential client figures: keep it out of git and out of shared links.
"""
import csv
import os
import re
import sys
import unicodedata

import openpyxl

MONTHS = ['ENERO', 'FEBRERO', 'MARZO', 'ABRIL', 'MAYO', 'JUNIO', 'JULIO', 'AGOSTO', 'SEPTIEMBRE', 'OCTUBRE', 'NOVIEMBRE', 'DICIEMBRE']
SECTIONS = [('WEBSITE', 'Website'), ('SOCIAL MEDIA', 'Social media'), ('DIGITAL MARKETING', 'Digital marketing / Events'),
            ('INFLUENCERS', 'Influencers'), ('OTROS', 'Other'), ('BRANDING', 'Branding / Design / Email'), ('DISENO', 'Branding / Design / Email')]

# Client-name rules (which Excel names are the same client) live in tools/client_aliases.py.
# That file holds real client names, so it is kept out of git; copy client_aliases_example.py to start one.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from client_aliases import ALIASES, RULES, ACRONYMS
except ImportError:
    from client_aliases_example import ALIASES, RULES, ACRONYMS
    print('note: tools/client_aliases.py not found, using the generic example rules', file=sys.stderr)


def plain(s):
    s = unicodedata.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode()
    return re.sub(r'\s+', ' ', s).strip().upper()


def nice(s):
    words = re.sub(r'\s+', ' ', str(s)).strip().split(' ')
    return ' '.join(w if w.upper() in ACRONYMS else (w[:1].upper() + w[1:].lower()) for w in words)


def by_rule(name):
    """(client, project or None) from RULES, or None. Keywords match whole words (WHE-WOMEN counts, WHEEL doesn't)."""
    padded = ' ' + re.sub(r'[^A-Z0-9 ]', ' ', name) + ' '
    for key, client in RULES:
        k = ' ' + key + ' '
        hit = k in padded or (len(key) > 4 and key in name)
        if hit:
            if re.match(r'\s*(WWW|HTTPS?)\b', padded):  # a web address used as the row name
                return client, None
            # the project is whatever is left once the keyword's words (or any word containing it), the client's
            # own words and filler words are removed: "MAQUETACION BORJA TRIOTICO" -> Borja · Maquetacion Triotico
            drop = set(key.split()) | set(plain(client).replace('/', ' ').split()) | {'AND', 'Y', 'DE', 'DEL', 'LA', 'EL', 'THE'}
            rest = [w for w in padded.split() if w not in drop and key not in w and not (len(key) > 4 and w in key)]
            return client, (nice(' '.join(rest)) if rest and len(' '.join(rest)) > 2 else None)
    return None


def section(v):
    s = plain(v)
    for key, label in SECTIONS:
        if s.startswith(key):
            return label
    return None


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def columns(ws):
    """(billed column, team cost column or None, team columns) for one month sheet."""
    for r in range(1, 5):
        row = [plain(ws.cell(r, c).value) for c in range(1, ws.max_column + 1)]
        if 'IMPORTE TOTAL' in row:
            f = row.index('IMPORTE TOTAL') + 1
            c = row.index('IMPORTE A PAGAR') + 1 if 'IMPORTE A PAGAR' in row else None
            return f, c, list(range(2, f))
    return 12, 13, list(range(3, 9))


def month_sheets(wb, years):
    """{'2024-08': worksheet} for every month sheet in the given years (the bigger sheet if there are two)."""
    out = {}
    for ws in wb.worksheets:
        title = plain(ws.title)
        found = re.search(r'(20\d\d)', title)
        mi = [i for i, m in enumerate(MONTHS) if title.startswith(m)]
        if not found or not mi or found.group(1) not in years:
            continue
        key = '%s-%02d' % (found.group(1), mi[0] + 1)
        if key not in out or ws.max_row > out[key].max_row:
            out[key] = ws
    return out


def main(src, out, year):
    wb = openpyxl.load_workbook(src, data_only=True)
    if '-' in year:
        y0, y1 = year.split('-')
        years = [str(y) for y in range(int(y0), int(y1) + 1)]
    else:
        years = [year]
    rows, merged, unnamed = [], {}, []
    sheets = month_sheets(wb, years)
    for month in sorted(sheets):
        ws = sheets[month]
        fcol, ccol, tcols = columns(ws)
        cur = 'Website'
        for r in range(1, ws.max_row + 1):
            a, b = ws.cell(r, 1).value, ws.cell(r, 2).value
            L, M = ws.cell(r, fcol).value, (ws.cell(r, ccol).value if ccol else None)
            sec = section(b) or (section(a) if not (is_num(L) or is_num(M)) else None)
            if sec:
                cur = sec
                continue
            name = plain(a)
            if not name or name in ('TOTAL', 'PROYECTOS') or not (is_num(L) or is_num(M)):
                continue
            fee, cost = (L if is_num(L) else 0), (M if is_num(M) else 0)
            if not fee and not cost:
                continue
            alias = ALIASES.get(name) or by_rule(name)
            if alias is None and len(name) > 40:  # a long product description used as the row name
                alias = (nice(name.split(' ')[0]), nice(' '.join(name.split(' ')[1:4])))
            client = alias[0] if alias else nice(str(a).strip())
            project = (alias[1] if alias and alias[1] else cur)
            team = sorted({str(ws.cell(r, c).value).strip().title() for c in tcols if isinstance(ws.cell(r, c).value, str) and ws.cell(r, c).value.strip() and plain(ws.cell(r, c).value) not in ('SI', 'NO')})
            rows.append([month, client, project, cur, ', '.join(team), round(fee, 2), round(cost, 2)])
            if alias and plain(client) != name:
                merged.setdefault((client, project), set()).add(str(a).strip())
        for r in range(3, ws.max_row + 1):  # amounts with no name: listed for the owner, not imported
            v = ws.cell(r, fcol).value
            if not plain(ws.cell(r, 1).value) and is_num(v) and v and any(plain(ws.cell(x, 1).value) == 'TOTAL' for x in range(r + 1, ws.max_row + 1)):
                unnamed.append('%s  %s row %d: %s billed' % (month, ws.title, r, v))
    rows.sort(key=lambda x: (x[0], x[1], x[2]))
    with open(out, 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh)
        w.writerow(['month', 'client', 'project', 'service', 'team', 'billed', 'team cost'])
        w.writerows(rows)
    by_month = {}
    for x in rows:
        t = by_month.setdefault(x[0], [0, 0, 0])
        t[0] += x[5]; t[1] += x[6]; t[2] += 1
    for m in sorted(by_month):
        f, c, n = by_month[m]
        print('%s  %2d rows  billed %10.2f  team %10.2f  margin %5.1f%%' % (m, n, f, c, (f - c) / f * 100 if f else 0))
    print('clients:', len({x[1] for x in rows}), '| projects:', len({(x[1], x[2], x[3]) for x in rows}), '| rows:', len(rows))
    report = out.rsplit('.', 1)[0] + '-review.txt'  # stays next to the CSV (private folder)
    with open(report, 'w', encoding='utf-8') as fh:
        fh.write('Names grouped under one client (please confirm):\n')
        for (c, p) in sorted(merged, key=lambda x: (x[0].lower(), str(x[1]))):
            fh.write('  %s · %s  <=  %s\n' % (c, p or '(service)', ' | '.join(sorted(merged[(c, p)]))))
        fh.write('\nRows with an amount but no name (not imported):\n' + ''.join('  ' + u + '\n' for u in unnamed))
    print('review list:', report)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else '2026')
