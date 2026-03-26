"""Flask API server entrypoint."""

from flask import Flask, jsonify, request, Response
from flask_cors import CORS
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

from src.api_server.routes.analytics import bp as analytics_bp
from src.api_server.routes.actors import bp as actors_bp
from src.api_server.routes.iocs import bp as iocs_bp
from src.utils import setup_logging

API_REQUESTS = Counter("cti_api_requests_total", "API requests", ["path", "method", "status"])


def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app)

    @app.after_request
    def record_metrics(response):
        API_REQUESTS.labels(request.path, request.method, response.status_code).inc()
        return response

    app.register_blueprint(iocs_bp)
    app.register_blueprint(actors_bp)
    app.register_blueprint(analytics_bp)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

    return app


app = create_app()
logger = setup_logging("api.server")


if __name__ == "__main__":
    logger.info("Starting API server")
    app.run(host="0.0.0.0", port=5000)
