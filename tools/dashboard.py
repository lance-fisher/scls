#!/usr/bin/env python3
"""
SCLS Dashboard Server

Serves a web dashboard for reviewing SCLS memory files.
Opens in browser automatically.

Usage:
    python tools/dashboard.py
    python tools/dashboard.py --port 8091

No dependencies beyond Python standard library.
"""

import http.server
import json
import os
import sys
import webbrowser
import re
from datetime import datetime
from urllib.parse import parse_qs, urlparse

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMORY_DIR = os.path.join(REPO_ROOT, "memory")
DEFAULT_PORT = 8091


def read_file(path):
    """Read a file and return its contents."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def parse_mistakes(content):
    """Parse mistake entries from markdown."""
    entries = []
    blocks = re.split(r'\n## ', content)
    for block in blocks[1:]:
        entry = {}
        for line in block.strip().split('\n'):
            line = line.strip('- ')
            if line.startswith('**Date**:'):
                entry['date'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**Context**:'):
                entry['context'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**Mistake**:'):
                entry['mistake'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**Fix**:'):
                entry['fix'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**Prevention rule**:'):
                entry['prevention'] = line.split(':', 1)[1].strip().strip('*')
        if entry:
            entries.append(entry)
    return entries


def parse_decisions(content):
    """Parse decision entries from markdown."""
    entries = []
    blocks = re.split(r'\n## ', content)
    for block in blocks[1:]:
        entry = {'title': block.split('\n')[0].strip()}
        for line in block.strip().split('\n'):
            line = line.strip('- ')
            if line.startswith('**Date**:'):
                entry['date'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**Decision**:'):
                entry['decision'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**Why this was chosen**:'):
                entry['reason'] = line.split(':', 1)[1].strip().strip('*')
        if entry.get('decision'):
            entries.append(entry)
    return entries


def parse_worklog(content):
    """Parse worklog entries from markdown."""
    entries = []
    blocks = re.split(r'\n## ', content)
    for block in blocks[1:]:
        entry = {'title': block.split('\n')[0].strip()}
        for line in block.strip().split('\n'):
            line = line.strip('- ')
            if line.startswith('**What was attempted**:'):
                entry['attempted'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**What worked**:'):
                entry['worked'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**What failed**:'):
                entry['failed'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**What is next**:'):
                entry['next'] = line.split(':', 1)[1].strip().strip('*')
        if entry.get('title'):
            entries.append(entry)
    return entries


def parse_guards(content):
    """Parse guard entries from markdown."""
    entries = []
    blocks = re.split(r'\n### ', content)
    for block in blocks[1:]:
        lines = block.strip().split('\n')
        entry = {'id': lines[0].strip()}
        for line in lines[1:]:
            line = line.strip('- ')
            if line.startswith('**Trigger**:'):
                entry['trigger'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**Action**:'):
                entry['action'] = line.split(':', 1)[1].strip().strip('*')
            elif line.startswith('**Added**:'):
                entry['added'] = line.split(':', 1)[1].strip().strip('*')
        if entry.get('trigger'):
            entries.append(entry)
    return entries


def get_dashboard_data():
    """Collect all SCLS data for the dashboard."""
    files = {
        'index': read_file(os.path.join(MEMORY_DIR, '00_INDEX.md')),
        'preferences': read_file(os.path.join(MEMORY_DIR, '01_PREFERENCES.md')),
        'mistakes': read_file(os.path.join(MEMORY_DIR, '02_MISTAKES.md')),
        'decisions': read_file(os.path.join(MEMORY_DIR, '03_DECISIONS.md')),
        'worklog': read_file(os.path.join(MEMORY_DIR, '04_WORKLOG.md')),
        'checklist': read_file(os.path.join(MEMORY_DIR, '05_CHECKLIST.md')),
        'guards': read_file(os.path.join(MEMORY_DIR, '06_TESTS_AND_GUARDS.md')),
    }

    return {
        'mistakes': parse_mistakes(files['mistakes']),
        'decisions': parse_decisions(files['decisions']),
        'worklog': parse_worklog(files['worklog']),
        'guards': parse_guards(files['guards']),
        'raw': files,
        'stats': {
            'mistakes': len(parse_mistakes(files['mistakes'])),
            'decisions': len(parse_decisions(files['decisions'])),
            'sessions': len(parse_worklog(files['worklog'])),
            'guards': len(parse_guards(files['guards'])),
        }
    }


DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SCLS Dashboard</title>
<style>
  :root {
    --bg: #0d1117;
    --surface: #161b22;
    --border: #30363d;
    --text: #c9d1d9;
    --text-muted: #8b949e;
    --accent: #58a6ff;
    --green: #3fb950;
    --red: #f85149;
    --orange: #d29922;
    --purple: #bc8cff;
  }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
  }
  .header {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 16px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .header h1 { font-size: 20px; font-weight: 600; }
  .header h1 span { color: var(--accent); }
  .header .subtitle { color: var(--text-muted); font-size: 13px; }
  .refresh-btn {
    background: var(--surface);
    color: var(--accent);
    border: 1px solid var(--border);
    padding: 6px 16px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 13px;
  }
  .refresh-btn:hover { background: var(--border); }
  .container { max-width: 1400px; margin: 0 auto; padding: 24px; }
  .stats-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 24px;
  }
  .stat-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 20px;
  }
  .stat-card .label { color: var(--text-muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; }
  .stat-card .value { font-size: 32px; font-weight: 700; margin-top: 4px; }
  .stat-card.sessions .value { color: var(--accent); }
  .stat-card.mistakes .value { color: var(--red); }
  .stat-card.decisions .value { color: var(--green); }
  .stat-card.guards .value { color: var(--orange); }
  .grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
    margin-bottom: 24px;
  }
  .panel {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    overflow: hidden;
  }
  .panel-header {
    padding: 12px 16px;
    border-bottom: 1px solid var(--border);
    font-weight: 600;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .panel-body { padding: 16px; max-height: 500px; overflow-y: auto; }
  .panel-body::-webkit-scrollbar { width: 6px; }
  .panel-body::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
  .entry {
    padding: 12px;
    border: 1px solid var(--border);
    border-radius: 6px;
    margin-bottom: 12px;
    font-size: 13px;
  }
  .entry:last-child { margin-bottom: 0; }
  .entry .entry-title { font-weight: 600; margin-bottom: 6px; color: var(--accent); }
  .entry .field { margin: 4px 0; }
  .entry .field-label { color: var(--text-muted); font-weight: 600; }
  .entry.mistake { border-left: 3px solid var(--red); }
  .entry.decision { border-left: 3px solid var(--green); }
  .entry.session { border-left: 3px solid var(--accent); }
  .entry.guard { border-left: 3px solid var(--orange); }
  .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; }
  .dot.red { background: var(--red); }
  .dot.green { background: var(--green); }
  .dot.blue { background: var(--accent); }
  .dot.orange { background: var(--orange); }
  .dot.purple { background: var(--purple); }
  .full-width { grid-column: 1 / -1; }
  .rules-list { list-style: none; }
  .rules-list li {
    padding: 8px 12px;
    border-bottom: 1px solid var(--border);
    font-size: 13px;
    display: flex;
    align-items: baseline;
    gap: 8px;
  }
  .rules-list li:last-child { border-bottom: none; }
  .rules-list .num {
    color: var(--text-muted);
    font-size: 11px;
    min-width: 20px;
  }
  .empty { color: var(--text-muted); font-style: italic; padding: 20px; text-align: center; }
  .tab-bar {
    display: flex;
    gap: 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 24px;
  }
  .tab {
    padding: 10px 20px;
    cursor: pointer;
    color: var(--text-muted);
    border-bottom: 2px solid transparent;
    font-size: 14px;
  }
  .tab:hover { color: var(--text); }
  .tab.active { color: var(--accent); border-bottom-color: var(--accent); }
  .tab-content { display: none; }
  .tab-content.active { display: block; }
  pre {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 16px;
    font-size: 12px;
    overflow-x: auto;
    white-space: pre-wrap;
    word-wrap: break-word;
  }
</style>
</head>
<body>

<div class="header">
  <div>
    <h1><span>SCLS</span> Dashboard</h1>
    <div class="subtitle">Scratchpad Continual Learning System</div>
  </div>
  <button class="refresh-btn" onclick="location.reload()">Refresh</button>
</div>

<div class="container">
  <div class="tab-bar">
    <div class="tab active" onclick="switchTab('overview')">Overview</div>
    <div class="tab" onclick="switchTab('worklog')">Worklog</div>
    <div class="tab" onclick="switchTab('mistakes')">Mistakes</div>
    <div class="tab" onclick="switchTab('decisions')">Decisions</div>
    <div class="tab" onclick="switchTab('guards')">Guards</div>
    <div class="tab" onclick="switchTab('raw')">Raw Files</div>
  </div>

  <div id="tab-overview" class="tab-content active">
    <div class="stats-row">
      <div class="stat-card sessions">
        <div class="label">Sessions</div>
        <div class="value" id="stat-sessions">0</div>
      </div>
      <div class="stat-card mistakes">
        <div class="label">Mistakes Logged</div>
        <div class="value" id="stat-mistakes">0</div>
      </div>
      <div class="stat-card decisions">
        <div class="label">Decisions</div>
        <div class="value" id="stat-decisions">0</div>
      </div>
      <div class="stat-card guards">
        <div class="label">Active Guards</div>
        <div class="value" id="stat-guards">0</div>
      </div>
    </div>

    <div class="grid">
      <div class="panel">
        <div class="panel-header"><span class="dot blue"></span> Latest Session</div>
        <div class="panel-body" id="latest-session"></div>
      </div>
      <div class="panel">
        <div class="panel-header"><span class="dot red"></span> Recent Mistakes</div>
        <div class="panel-body" id="recent-mistakes"></div>
      </div>
      <div class="panel full-width">
        <div class="panel-header"><span class="dot purple"></span> Operating Rules</div>
        <div class="panel-body">
          <ol class="rules-list" id="rules-list"></ol>
        </div>
      </div>
    </div>
  </div>

  <div id="tab-worklog" class="tab-content">
    <div class="panel">
      <div class="panel-header"><span class="dot blue"></span> Session History</div>
      <div class="panel-body" id="all-sessions" style="max-height:none"></div>
    </div>
  </div>

  <div id="tab-mistakes" class="tab-content">
    <div class="panel">
      <div class="panel-header"><span class="dot red"></span> All Mistakes</div>
      <div class="panel-body" id="all-mistakes" style="max-height:none"></div>
    </div>
  </div>

  <div id="tab-decisions" class="tab-content">
    <div class="panel">
      <div class="panel-header"><span class="dot green"></span> All Decisions</div>
      <div class="panel-body" id="all-decisions" style="max-height:none"></div>
    </div>
  </div>

  <div id="tab-guards" class="tab-content">
    <div class="panel">
      <div class="panel-header"><span class="dot orange"></span> Active Guards</div>
      <div class="panel-body" id="all-guards" style="max-height:none"></div>
    </div>
  </div>

  <div id="tab-raw" class="tab-content">
    <div class="grid">
      <div class="panel"><div class="panel-header">00_INDEX.md</div><div class="panel-body"><pre id="raw-index"></pre></div></div>
      <div class="panel"><div class="panel-header">01_PREFERENCES.md</div><div class="panel-body"><pre id="raw-preferences"></pre></div></div>
      <div class="panel"><div class="panel-header">02_MISTAKES.md</div><div class="panel-body"><pre id="raw-mistakes"></pre></div></div>
      <div class="panel"><div class="panel-header">03_DECISIONS.md</div><div class="panel-body"><pre id="raw-decisions"></pre></div></div>
      <div class="panel"><div class="panel-header">04_WORKLOG.md</div><div class="panel-body"><pre id="raw-worklog"></pre></div></div>
      <div class="panel"><div class="panel-header">06_TESTS_AND_GUARDS.md</div><div class="panel-body"><pre id="raw-guards"></pre></div></div>
    </div>
  </div>
</div>

<script>
const DATA = __DATA_PLACEHOLDER__;

function switchTab(name) {
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.getElementById('tab-' + name).classList.add('active');
  event.target.classList.add('active');
}

function renderSession(s) {
  return `<div class="entry session">
    <div class="entry-title">${esc(s.title)}</div>
    ${field('Attempted', s.attempted)}
    ${field('Worked', s.worked)}
    ${field('Failed', s.failed)}
    ${field('Next', s.next)}
  </div>`;
}

function renderMistake(m) {
  return `<div class="entry mistake">
    <div class="entry-title">${esc(m.date || 'Unknown date')}</div>
    ${field('Context', m.context)}
    ${field('Mistake', m.mistake)}
    ${field('Fix', m.fix)}
    ${field('Prevention', m.prevention)}
  </div>`;
}

function renderDecision(d) {
  return `<div class="entry decision">
    <div class="entry-title">${esc(d.title)}</div>
    ${field('Decision', d.decision)}
    ${field('Reason', d.reason)}
    ${d.date ? field('Date', d.date) : ''}
  </div>`;
}

function renderGuard(g) {
  return `<div class="entry guard">
    <div class="entry-title">${esc(g.id)}</div>
    ${field('Trigger', g.trigger)}
    ${field('Action', g.action)}
    ${g.added ? field('Added', g.added) : ''}
  </div>`;
}

function field(label, value) {
  if (!value) return '';
  return `<div class="field"><span class="field-label">${label}:</span> ${esc(value)}</div>`;
}

function esc(s) {
  if (!s) return '';
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

function renderList(items, renderer, emptyMsg) {
  if (!items || items.length === 0) return `<div class="empty">${emptyMsg}</div>`;
  return items.map(renderer).join('');
}

// Stats
document.getElementById('stat-sessions').textContent = DATA.stats.sessions;
document.getElementById('stat-mistakes').textContent = DATA.stats.mistakes;
document.getElementById('stat-decisions').textContent = DATA.stats.decisions;
document.getElementById('stat-guards').textContent = DATA.stats.guards;

// Overview
const latestSession = DATA.worklog.length > 0 ? DATA.worklog[DATA.worklog.length - 1] : null;
document.getElementById('latest-session').innerHTML = latestSession
  ? renderSession(latestSession)
  : '<div class="empty">No sessions logged yet.</div>';

const recentMistakes = DATA.mistakes.slice(-3).reverse();
document.getElementById('recent-mistakes').innerHTML = renderList(
  recentMistakes, renderMistake, 'No mistakes logged yet.'
);

// Rules
const rules = [
  'No em dashes. Use periods or line breaks.',
  'No fluff, motivational language, or filler.',
  'Prefer structured lists, headings, and short paragraphs.',
  'ISO date format only (YYYY-MM-DD).',
  'Every mistake entry must end with a prevention rule.',
  'Every preference must include an example.',
  'Read memory files before acting. Update them after acting.',
  'If uncertain, write the uncertainty and a test plan to memory.',
  'Do not guess silently. Log it.',
  'Optimize for compounding usefulness across days and weeks.'
];
document.getElementById('rules-list').innerHTML = rules.map((r, i) =>
  `<li><span class="num">${i+1}.</span> ${esc(r)}</li>`
).join('');

// Full lists
document.getElementById('all-sessions').innerHTML = renderList(
  [...DATA.worklog].reverse(), renderSession, 'No sessions logged yet.'
);
document.getElementById('all-mistakes').innerHTML = renderList(
  [...DATA.mistakes].reverse(), renderMistake, 'No mistakes logged yet.'
);
document.getElementById('all-decisions').innerHTML = renderList(
  [...DATA.decisions].reverse(), renderDecision, 'No decisions logged yet.'
);
document.getElementById('all-guards').innerHTML = renderList(
  DATA.guards, renderGuard, 'No guards defined yet.'
);

// Raw files
document.getElementById('raw-index').textContent = DATA.raw.index;
document.getElementById('raw-preferences').textContent = DATA.raw.preferences;
document.getElementById('raw-mistakes').textContent = DATA.raw.mistakes;
document.getElementById('raw-decisions').textContent = DATA.raw.decisions;
document.getElementById('raw-worklog').textContent = DATA.raw.worklog;
document.getElementById('raw-guards').textContent = DATA.raw.guards;
</script>
</body>
</html>"""


class DashboardHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/data':
            data = get_dashboard_data()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(data).encode())
        else:
            data = get_dashboard_data()
            html = DASHBOARD_HTML.replace('__DATA_PLACEHOLDER__', json.dumps(data))
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            self.wfile.write(html.encode())

    def log_message(self, format, *args):
        pass


def main():
    port = DEFAULT_PORT
    if len(sys.argv) > 1:
        for i, arg in enumerate(sys.argv[1:]):
            if arg == '--port' and i + 2 < len(sys.argv):
                port = int(sys.argv[i + 2])
            elif arg.isdigit():
                port = int(arg)

    server = http.server.HTTPServer(('127.0.0.1', port), DashboardHandler)
    print(f"SCLS Dashboard running at http://localhost:{port}")
    print("Press Ctrl+C to stop.")

    try:
        webbrowser.open(f'http://localhost:{port}')
    except Exception:
        pass

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        server.server_close()


if __name__ == '__main__':
    main()
