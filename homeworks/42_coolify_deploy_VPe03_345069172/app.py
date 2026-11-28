import os

from flask import Flask, jsonify

app = Flask(__name__)
VERSION = '1.0'


@app.get('/health')
def health():
    return jsonify(status='ok', version=VERSION, revision=os.getenv('APP_REVISION', 'local'))


@app.get('/calc/<int:a>/<int:b>')
def calculate(a, b):
    return jsonify(a=a, b=b, sum=a + b)
