import logging
import os
import sqlite3
from contextlib import closing

from flask import Flask, jsonify, request


def create_app(database=None):
    app = Flask(__name__)
    database = database or os.getenv('LEADS_DB', 'leads.sqlite3')

    @app.post('/lead')
    def lead():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(error='Нужен JSON-объект.'), 400
        fields = ('name', 'contact', 'source', 'comment')
        for field in fields:
            value = body.get(field, '')
            if not isinstance(value, str) or len(value) > 2000:
                return jsonify(error=f'{field}: нужна строка до 2000 символов.'), 400
        values = tuple(body.get(field, '').strip() for field in fields)
        if not values[1]:
            return jsonify(error='Укажи контакт в поле contact.'), 400
        try:
            with closing(sqlite3.connect(database, timeout=3)) as conn, conn:
                conn.execute('''CREATE TABLE IF NOT EXISTS leads (
                    id INTEGER PRIMARY KEY, name TEXT NOT NULL, contact TEXT NOT NULL,
                    source TEXT NOT NULL, comment TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
                row = conn.execute('INSERT INTO leads(name,contact,source,comment) VALUES(?,?,?,?)', values)
                lead_id = row.lastrowid
        except sqlite3.Error as error:
            app.logger.error('lead_storage_failed type=%s', type(error).__name__)
            return jsonify(error='Не удалось сохранить заявку.'), 500
        app.logger.info('lead_received id=%s', lead_id)
        return jsonify(id=lead_id, status='accepted'), 201

    return app


app = create_app()
app.logger.setLevel(logging.INFO)
