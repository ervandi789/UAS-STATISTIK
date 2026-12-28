"""REST API Flask (WSGI), dijalankan dengan server produksi Waitress."""
import logging
import time

from flask import Flask, jsonify
from waitress import serve

from config import ENDPOINT, HOST, IO_DELAY_S, PAYLOAD, PORT

app = Flask(__name__)
logging.getLogger("waitress.queue").setLevel(logging.ERROR)  # redam peringatan antrean


@app.get(ENDPOINT)
def get_data():
    time.sleep(IO_DELAY_S)  # I/O blocking
    return jsonify(PAYLOAD)


if __name__ == "__main__":
    # 100 thread = sama dengan jumlah concurrent users
    serve(app, host=HOST, port=PORT, threads=100, connection_limit=1000)
