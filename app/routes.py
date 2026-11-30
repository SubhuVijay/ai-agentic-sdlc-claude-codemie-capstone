from flask import render_template, request, redirect, url_for, flash, jsonify
from app import app, db
from app.errors import wants_json_response, make_error, VALIDATION_ERROR
from app.models import Entry

TITLE_MAX = 64
DESCRIPTION_MAX = 120

def _text(value):
    return value.strip() if isinstance(value, str) else value


def read_entry_form(form):
    values = {
        'title': _text(form.get('title')) or '',
        'description': _text(form.get('description')) or '',
    }
    errors = {}
    for field in ('title', 'description'):
        if not isinstance(values[field], str):
            errors[field] = '%s must be a string.' % field.capitalize()
            values[field] = ''
    if 'title' in errors:
        pass
    elif not values['title']:
        errors['title'] = 'Title is required.'
    elif len(values['title']) > TITLE_MAX:
        errors['title'] = 'Title must be %d characters or fewer.' % TITLE_MAX
    if 'description' in errors:
        pass
    elif not values['description']:
        errors['description'] = 'Description is required.'
    elif len(values['description']) > DESCRIPTION_MAX:
        errors['description'] = 'Description must be %d characters or fewer.' % DESCRIPTION_MAX
    return values, errors


def read_entry_request():
    """Read and validate the entry payload: JSON for API callers, form data otherwise."""
    if request.is_json:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return {}, {'body': 'Request body must be a JSON object.'}
    else:
        data = request.form
    values, errors = read_entry_form(data)
    if 'status' in data:
        status = data.get('status')
        if request.is_json and not isinstance(status, bool):
            errors['status'] = 'Status must be a boolean.'
        else:
            values['status'] = status
    return values, errors


def entry_json(entry):
    return {'id': entry.id, 'title': entry.title, 'description': entry.description, 'status': entry.status}


def validation_error_response(errors):
    return make_error(VALIDATION_ERROR, 'Validation failed.', 400, errors)


@app.route('/')
def index():
    entries = Entry.query.order_by(Entry.id).all()
    return render_template('index.html', entries=entries)

@app.route('/index')
def index_alias():
    return redirect(url_for('index'))

@app.route('/entries/new')
def new_entry():
    return render_template('entry_form.html', heading='Create entry', submit_label='Create',
                           form_action=url_for('create_entry'), values={}, errors={})

@app.route('/entries', methods=['POST'])
def create_entry():
    values, errors = read_entry_request()
    if errors and wants_json_response():
        return validation_error_response(errors)
    if errors:
        return render_template('entry_form.html', heading='Create entry', submit_label='Create',
                               form_action=url_for('create_entry'), values=values, errors=errors)
    entry = Entry(title=values['title'], description=values['description'])
    if request.is_json:
        entry.status = values.get('status', False)
    db.session.add(entry)
    db.session.commit()
    if wants_json_response():
        return jsonify(entry_json(entry)), 201
    flash('Entry created.', 'success')
    return redirect(url_for('index'))

@app.route('/add', methods=['POST'])
def add():
    if request.is_json:
        return create_entry()
    return redirect(url_for('create_entry'), code=307)

@app.route('/entries/<int:id>/edit')
def edit_entry(id):
    entry = Entry.query.get_or_404(id)
    return render_template('entry_form.html', heading='Edit entry', submit_label='Update',
                           form_action=url_for('update_entry', id=entry.id),
                           values={'title': entry.title, 'description': entry.description}, errors={})

@app.route('/entries/<int:id>', methods=['POST'])
def update_entry(id):
    entry = Entry.query.get_or_404(id)
    values, errors = read_entry_request()
    if errors and wants_json_response():
        return validation_error_response(errors)
    if errors:
        return render_template('entry_form.html', heading='Edit entry', submit_label='Update',
                               form_action=url_for('update_entry', id=entry.id), values=values, errors=errors)
    entry.title = values['title']
    entry.description = values['description']
    if request.is_json and 'status' in values:
        entry.status = values['status']
    db.session.commit()
    if wants_json_response():
        return jsonify(entry_json(entry))
    flash('Entry updated.', 'success')
    return redirect(url_for('index'))

@app.route('/update/<int:id>')
def updateRoute(id):
    return redirect(url_for('edit_entry', id=id))

@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    if request.is_json:
        return update_entry(id)
    return redirect(url_for('update_entry', id=id), code=307)

@app.route('/entries/<int:id>/delete')
def confirm_delete_entry(id):
    entry = Entry.query.get_or_404(id)
    return render_template('entry_delete_confirm.html', entry=entry)

@app.route('/entries/<int:id>/delete', methods=['POST'])
def delete_entry(id):
    entry = Entry.query.get_or_404(id)
    db.session.delete(entry)
    db.session.commit()
    flash('Entry deleted.', 'success')
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete(id):
    return redirect(url_for('confirm_delete_entry', id=id))

@app.route('/entries/<int:id>/toggle', methods=['POST'])
def toggle_entry(id):
    entry = Entry.query.get_or_404(id)
    entry.status = not entry.status
    db.session.commit()
    flash('Entry marked as done.' if entry.status else 'Entry marked as not done.', 'success')
    return redirect(url_for('index'))

@app.route('/turn/<int:id>')
def turn(id):
    return redirect(url_for('index'))

