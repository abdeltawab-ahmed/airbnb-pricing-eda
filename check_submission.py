# check_submission.py
# Structural checks for the StayWise Listing Price Explorer guided project.
# Run from the project folder (the one with README.md and airbnb_eda.ipynb):
#     python check_submission.py
# Standard library only. It does NOT run the notebook: restart the kernel, Run All
# and save the notebook first, then run this script.
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path('.')
problems = []
notes = []


def need(condition, message):
    if not condition:
        problems.append(message)
    return bool(condition)


def read_text(name):
    path = ROOT / name
    return path.read_text(encoding='utf-8') if path.is_file() else ''


# 1. Files and folders
for name in ['README.md', 'analysis_plan.md', 'EDA_REPORT.md', 'airbnb_eda.ipynb']:
    need((ROOT / name).is_file(), 'Missing file: ' + name)
need((ROOT / 'figures').is_dir(), 'Missing folder: figures/')
need((ROOT / 'requirements.txt').is_file(), 'Missing requirements.txt (run: pip freeze > requirements.txt)')

# 2. analysis_plan.md
plan = read_text('analysis_plan.md')
if plan:
    need(re.search(r'^#+[ ]*Data check', plan, re.M), "analysis_plan.md: no 'Data check' heading")
    need(len(re.findall(r'[*][*]Q[0-9]+[.][*][*]', plan)) >= 4, 'analysis_plan.md: fewer than 4 numbered questions (**Q1.** ...)')
    need(len(re.findall(r'exploratory, not a conclusion', plan, re.I)) >= 3, "analysis_plan.md: fewer than 3 hypotheses marked 'exploratory, not a conclusion'")
    need('snapshot' in plan.lower(), 'analysis_plan.md: the single-snapshot limitation is not mentioned')
    need('missing columns' in plan.lower(), "analysis_plan.md: no 'Missing columns' part in the Data check")

# 3. EDA_REPORT.md
report = read_text('EDA_REPORT.md')
if report:
    headings = [h.strip() for h in re.findall(r'^##[ ]+(.+)$', report, re.M)]
    for h in ['Summary', 'Business Question', 'Data', 'Findings', 'Limitations', 'Next Steps', 'How to Reproduce']:
        need(h in headings, "EDA_REPORT.md: missing section '## " + h + "'")
    left = re.findall(r'[{][A-Za-z_ ]+[}]', report)
    need(not left, 'EDA_REPORT.md: unfilled placeholders ' + str(sorted(set(left))))
    for rel in sorted(set(re.findall(r'figures/[A-Za-z0-9_./-]+[.](?:png|html|csv)', report))):
        need((ROOT / rel).is_file(), 'EDA_REPORT.md links a file that does not exist: ' + rel)
    need('EXPLORATORY' in report, 'EDA_REPORT.md: no EXPLORATORY label found')
    need(len(report.split()) > 150, 'EDA_REPORT.md looks empty: write the sections')
    for number, line in enumerate(report.splitlines(), 1):
        if line.lstrip().startswith('|'):
            continue  # table rows may quote an AI claim
        if re.search(r'(^|[^A-Za-z])(causes|proves|proven)([^A-Za-z]|$)', line, re.I):
            problems.append('EDA_REPORT.md line ' + str(number) + ': wording that claims a cause or a proof; use "is associated with"')

# 4. Notebook saved after a fresh run
nb_path = ROOT / 'airbnb_eda.ipynb'
if nb_path.is_file():
    nb = None
    try:
        nb = json.loads(nb_path.read_text(encoding='utf-8'))
    except json.JSONDecodeError as error:
        problems.append('airbnb_eda.ipynb is not valid JSON: ' + str(error))
    if nb:
        code_cells = [c for c in nb.get('cells', [])
                      if c.get('cell_type') == 'code' and ''.join(c.get('source', [])).strip()]
        source = ' '.join(''.join(c.get('source', [])) for c in code_cells)
        if need(code_cells, 'airbnb_eda.ipynb has no code cells'):
            failing = [i for i, c in enumerate(code_cells, 1)
                       if any(o.get('output_type') == 'error' for o in c.get('outputs', []))]
            need(not failing, 'airbnb_eda.ipynb: cells with an error output: ' + str(failing))
            counts = [c.get('execution_count') for c in code_cells]
            if need(all(n is not None for n in counts), 'airbnb_eda.ipynb: some code cells were never run (Restart, then Run All, then save)'):
                need(counts == list(range(1, len(counts) + 1)),
                     'airbnb_eda.ipynb: execution counts are not 1..n, so it was not saved after a fresh Restart and Run All')
            match = re.search(r'N_RESAMPLES[ ]*=[ ]*([0-9]+)', source)
            need(match and int(match.group(1)) >= 5000, 'Bootstrap: N_RESAMPLES must be at least 5000')
            need('default_rng' in source and 'SEED' in source, 'Bootstrap: use a fixed SEED with np.random.default_rng')
            need('regex=True' in source, 'Price conversion: str.replace needs regex=True')
            need('startswith' in source and 'Exclude' in source, 'Data-quality log: the reconciliation of raw rows minus logged exclusions is missing')

# 5. Findings log
log_path = ROOT / 'figures' / 'findings_log.csv'
if need(log_path.is_file(), 'Missing figures/findings_log.csv'):
    with log_path.open(newline='', encoding='utf-8') as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames
        rows = list(reader)
    need(columns == ['ai_claim', 'evidence', 'status'], 'findings_log.csv: columns must be exactly ai_claim, evidence, status')
    need(len(rows) >= 3, 'findings_log.csv: at least 3 AI-suggested hypotheses are needed')
    allowed = {'Rejected', 'Not supported', 'Exploratory'}
    bad = [r.get('status') for r in rows if r.get('status') not in allowed]
    need(not bad, 'findings_log.csv: statuses not allowed: ' + str(bad))
    weak = [(r.get('ai_claim') or '')[:40] for r in rows if 'n = ' not in (r.get('evidence') or '')]
    need(not weak, 'findings_log.csv: evidence without a sample size (n = ...): ' + str(weak))

# 6. Figures and the interactive chart
fig_dir = ROOT / 'figures'
if fig_dir.is_dir():
    pngs = sorted(p.name for p in fig_dir.glob('*.png'))
    notes.append('PNG charts in figures/: ' + str(len(pngs)))
    html_files = sorted(fig_dir.glob('*.html'))
    if need(html_files, 'figures/ has no .html file (save the Plotly chart with write_html)'):
        ok = [p.name for p in html_files
              if 'exploratory' in p.read_text(encoding='utf-8', errors='ignore').lower()]
        need(ok, 'No HTML chart in figures/ has the word Exploratory in its title')
        if any('test' in p.name for p in html_files):
            notes.append('A test HTML file is still in figures/: delete it before you submit')

# 7. Secrets scan (the files you submit)
for name in ['README.md', 'analysis_plan.md', 'EDA_REPORT.md', 'airbnb_eda.ipynb']:
    text = read_text(name)
    if re.search(r'(api[_-]?key|secret|token)[ ]*[=:][ ]*[A-Za-z0-9]', text, re.I):
        problems.append(name + ': looks like it contains a key or secret. Remove it and change the key.')

print('Checks finished.')
for n in notes:
    print('NOTE:', n)
if problems:
    print(str(len(problems)) + ' problem(s) to fix:')
    for p in problems:
        print(' -', p)
    sys.exit(1)
print('No structural problems found. Now compare every number in EDA_REPORT.md with your notebook output.')
