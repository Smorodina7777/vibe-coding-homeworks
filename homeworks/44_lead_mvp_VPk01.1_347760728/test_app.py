import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from app import create_app


class LeadTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / 'leads.sqlite3'
        self.app = create_app(self.db)
        self.client = self.app.test_client()

    def test_acceptance_saves_row_and_logs_notification(self):
        with self.assertLogs(self.app.logger, 'INFO') as logs:
            response = self.client.post('/lead', json=dict(name='Лена', contact='demo@example.test',
                                                            source='form', comment='Тест'))
        self.assertEqual(response.status_code, 201)
        self.assertIn('lead_received id=1', logs.output[0])
        self.assertNotIn('demo@example.test', logs.output[0])
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute('SELECT name, contact, source, comment FROM leads').fetchone(),
                             ('Лена', 'demo@example.test', 'form', 'Тест'))

    def test_invalid_input(self):
        for body in ({}, {'contact': ' '}, {'contact': 1}, []):
            self.assertEqual(self.client.post('/lead', json=body).status_code, 400)
        self.assertEqual(self.client.post('/lead', data='{', content_type='application/json').status_code, 400)
        self.assertFalse(self.db.exists())

    def test_database_failure_is_logged(self):
        app = create_app(self.db.parent / 'missing' / 'db.sqlite3')
        with self.assertLogs(app.logger, 'ERROR') as logs:
            response = app.test_client().post('/lead', json={'contact': 'demo@example.test'})
        self.assertEqual(response.status_code, 500)
        self.assertIn('lead_storage_failed', logs.output[0])
