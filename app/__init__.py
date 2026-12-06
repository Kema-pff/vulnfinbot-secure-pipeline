from flask import Flask, jsonify

from .routes import bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["JSON_SORT_KEYS"] = False
    app.register_blueprint(bp)

    @app.after_request
    def add_security_headers(resp):
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        resp.headers["Cross-Origin-Opener-Policy"] = "same-origin"
        resp.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        return resp

    def _err(code, msg):
        return jsonify({"error": msg}), code

    @app.errorhandler(400)
    def bad_request(_e):
        return _err(400, "Bad request")

    @app.errorhandler(404)
    def not_found(_e):
        return _err(404, "Not found")

    @app.errorhandler(405)
    def not_allowed(_e):
        return _err(405, "Method not allowed")

    @app.errorhandler(413)
    def too_large(_e):
        return _err(413, "Request too large")

    @app.errorhandler(415)
    def unsupported(_e):
        return _err(415, "Content-Type must be application/json")

    @app.errorhandler(Exception)
    def unexpected(_e):
        # no stack traces or internals in the response
        return _err(500, "Internal server error")

    return app
