"""One paid ProxyAPI request on a fictional ticket, through the project endpoint."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from app import create_app


with TemporaryDirectory() as folder:
    path = Path(folder) / 'demo.sqlite3'
    example = {'text': 'В учебном счёте не учли промокод.', 'channel': 'form', 'client_id': 'demo-1'}
    response = create_app(path).test_client().post('/triage', json=example)
    if response.status_code != 200:
        raise SystemExit(f'HTTP {response.status_code}')
    with closing(sqlite3.connect(path)) as db:
        text, result, error = db.execute('SELECT text,result,error FROM tickets').fetchone()
    if error or text != example['text'] or json.loads(result) != {k: v for k, v in response.json.items() if k != 'id'}:
        raise SystemExit(f'Live model or SQLite check failed: {error or "record mismatch"}')
    print('POST /triage HTTP 200; matching SQLite row; no fallback')
    print(json.dumps(response.json, ensure_ascii=False))
