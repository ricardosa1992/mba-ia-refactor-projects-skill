from datetime import datetime

from flask import jsonify


class HealthController:
    def health(self):
        return jsonify({"status": "ok", "timestamp": str(datetime.now())})

    def index(self):
        return jsonify({"message": "Task Manager API", "version": "1.0"})
