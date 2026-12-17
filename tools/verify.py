"""Run the independent worksheet suites without colliding src imports."""
from pathlib import Path
import subprocess
import sys
import json
import uuid

root = Path(__file__).resolve().parents[1]
results = []
for directory in ['1-ws1/ca', '1-ws1/llm', '2-ws2/ge', '3-open']:
    completed = subprocess.run([sys.executable, '-m', 'pytest', '-v', '-p', 'no:cacheprovider'], cwd=root/directory, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = root/directory/'results'
    out.mkdir(exist_ok=True)
    (out/'pytest.txt').write_text(completed.stdout+completed.stderr, encoding='utf-8')
    results.append(dict(suite=directory, exit_code=completed.returncode))
    print(directory, completed.returncode, flush=True)
(root/'test_results.json').write_text(json.dumps(results, indent=2))
sys.exit(any(r['exit_code'] for r in results))
