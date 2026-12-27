from flask import Flask, jsonify


def create_app():
    app = Flask(__name__)

    @app.get("/api/health")
    def healthcheck():
        return jsonify({
            "status": "UP",
            "service": "Enterprise Smart Library Management Platform",
            "version": "1.0.0"
        }), 200

    return app
