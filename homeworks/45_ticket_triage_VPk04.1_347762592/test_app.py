import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock

from app import create_app


class TriageTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / 'tickets.sqlite3'
        self.model = Mock(return_value=dict(category='billing', draft_reply='Проверим счёт.',
                                            confidence='high', escalate=False))
        self.client = create_app(self.db, self.model, limit=1).test_client()
        self.body = dict(text='В счёте лишняя строка.', channel='form', client_id='demo-1')

    def row(self):
        with closing(sqlite3.connect(self.db)) as db:
            return db.execute('SELECT text, result, error FROM tickets').fetchone()

    def test_model_result_and_rate_limit(self):
        response = self.client.post('/triage', json=self.body)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['category'], 'billing')
        self.assertEqual(self.row()[0], self.body['text'])
        self.assertEqual(json.loads(self.row()[1]), self.model.return_value)
        self.assertIsNone(self.row()[2])
        self.assertEqual(self.client.post('/triage', json=self.body).status_code, 429)
        self.model.assert_called_once_with(self.body['text'], 'form')
        self.assertEqual(self.client.post('/triage', json={**self.body, 'client_id': 'demo-2'}).status_code, 200)

    def test_model_failure_escalates_and_is_saved(self):
        self.model.side_effect = TimeoutError
        response = self.client.post('/triage', json=self.body)
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json['escalate'], True)
        self.assertIn('оператору', response.json['draft_reply'])
        self.assertEqual(self.row()[2], 'TimeoutError')

    def test_invalid_input_does_not_call_model(self):
        for update in ({'text': ' '}, {'text': 'x' * 2001}, {'channel': 'sms'}, {'client_id': None}):
            self.assertEqual(self.client.post('/triage', json={**self.body, **update}).status_code, 400)
        self.model.assert_not_called()

    def test_malformed_model_json_escalates(self):
        self.model.return_value = {'category': 'unknown'}
        self.assertIs(self.client.post('/triage', json=self.body).json['escalate'], True)
        self.assertEqual(self.row()[2], 'ValueError')
