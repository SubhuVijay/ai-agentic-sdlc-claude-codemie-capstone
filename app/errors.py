from flask import jsonify, render_template, request
from flask_wtf.csrf import CSRFError
from werkzeug.exceptions import HTTPException

from app import app, db

# Codes from the ASC design docs. UNAUTHORIZED/FORBIDDEN are reserved for the auth/RBAC stories.
VALIDATION_ERROR = 'VALIDATION_ERROR'
UNAUTHORIZED = 'UNAUTHORIZED'
FORBIDDEN = 'FORBIDDEN'
NOT_FOUND = 'NOT_FOUND'
CONFLICT = 'CONFLICT'
INTERNAL_ERROR = 'INTERNAL_ERROR'

_STATUS_TO_CODE = {
    400: VALIDATION_ERROR,
    401: UNAUTHORIZED,
    403: FORBIDDEN,
    404: NOT_FOUND,
    409: CONFLICT,
}


def wants_json_response():
    """True for API callers: JSON body, or Accept prefers JSON over HTML."""
    if request.is_json:
        return True
    best = request.accept_mimetypes.best_match(['text/html', 'application/json'])
    return best == 'application/json' and \
        request.accept_mimetypes['application/json'] > request.accept_mimetypes['text/html']


def make_error(error_code, message, http_status, field_errors=None):
    body = {'errorCode': error_code, 'message': message}
    if field_errors:
        body['fieldErrors'] = [{'field': f, 'message': m} for f, m in field_errors.items()] \
            if isinstance(field_errors, dict) else list(field_errors)
    return jsonify(body), http_status


@app.errorhandler(404)
def not_found(e):
    if wants_json_response():
        return make_error(NOT_FOUND, 'Resource not found.', 404)
    return render_template('errors/404.html'), 404


@app.errorhandler(500)
def server_error(e):
    db.session.rollback()
    if wants_json_response():
        return make_error(INTERNAL_ERROR, 'An unexpected error occurred.', 500)
    return render_template('errors/500.html'), 500


@app.errorhandler(CSRFError)
def csrf_error(e):
    if wants_json_response():
        return make_error(VALIDATION_ERROR, e.description, 400)
    return e.get_response()


def _http_error(e):
    # Only for API callers; HTML callers keep Werkzeug's default response.
    if wants_json_response() and e.code in _STATUS_TO_CODE:
        return make_error(_STATUS_TO_CODE[e.code], e.description, e.code)
    return e


for _code in (400, 401, 403, 409):
    app.register_error_handler(_code, _http_error)
