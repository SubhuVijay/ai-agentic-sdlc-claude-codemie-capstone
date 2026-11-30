def post_json(client, csrf, path, payload):
    return client.post(path, json=payload, headers={'X-CSRFToken': csrf()})


def fields(resp):
    return {e['field'] for e in resp.get_json()['fieldErrors']}


def test_missing_fields_returns_validation_error(client, csrf, entry_count):
    resp = post_json(client, csrf, '/add', {})
    assert resp.status_code == 400
    body = resp.get_json()
    assert body['errorCode'] == 'VALIDATION_ERROR'
    assert fields(resp) == {'title', 'description'}
    assert entry_count() == 0


def test_title_too_long(client, csrf, entry_count):
    resp = post_json(client, csrf, '/add', {'title': 'x' * 65, 'description': 'ok'})
    assert resp.status_code == 400
    assert resp.get_json()['errorCode'] == 'VALIDATION_ERROR'
    assert 'title' in fields(resp)
    assert entry_count() == 0


def test_non_boolean_status_rejected(client, csrf):
    resp = post_json(client, csrf, '/add', {'title': 't', 'description': 'd', 'status': 'yes'})
    assert resp.status_code == 400
    assert 'status' in fields(resp)


def test_valid_json_create(client, csrf, entry_count):
    resp = post_json(client, csrf, '/add', {'title': 't', 'description': 'd'})
    assert resp.status_code == 201
    assert entry_count() == 1


def test_not_found_for_api_caller(client):
    resp = client.get('/entries/999/edit', headers={'Accept': 'application/json'})
    assert resp.status_code == 404
    assert resp.get_json()['errorCode'] == 'NOT_FOUND'


def test_not_found_html_unchanged(client):
    resp = client.get('/entries/999/edit')
    assert resp.status_code == 404
    assert resp.mimetype == 'text/html'


def test_unexpected_exception_returns_internal_error(app, client, monkeypatch):
    import app.routes as routes
    monkeypatch.setattr(routes.Entry, 'query', property(lambda self: 1 / 0), raising=False)
    app.config['PROPAGATE_EXCEPTIONS'] = False
    resp = client.get('/', headers={'Accept': 'application/json'})
    assert resp.status_code == 500
    body = resp.get_json()
    assert body['errorCode'] == 'INTERNAL_ERROR'
    assert 'Traceback' not in body['message']
