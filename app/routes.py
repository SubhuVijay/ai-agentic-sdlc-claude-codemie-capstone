from math import ceil

from flask import render_template, request, redirect, url_for, flash, jsonify
from sqlalchemy import func, or_
from app import app, db
from app.errors import wants_json_response, make_error, VALIDATION_ERROR
from app.models import Entry

TITLE_MAX = 64
DESCRIPTION_MAX = 120

PAGE_SIZE = 10
QUERY_MAX = 120
STATUS_FILTERS = ('all', 'done', 'not_done')
DEFAULT_SORT = 'id_asc'
SORTS = {
    'id_asc': lambda: (Entry.id.asc(),),
    'title_asc': lambda: (func.lower(Entry.title).asc(), Entry.id.asc()),
    'title_desc': lambda: (func.lower(Entry.title).desc(), Entry.id.asc()),
    'status_asc': lambda: (Entry.status.asc(), Entry.id.asc()),
    'status_desc': lambda: (Entry.status.desc(), Entry.id.asc()),
}
SORT_LABELS = [('id_asc', 'Oldest first'), ('title_asc', 'Title A-Z'), ('title_desc', 'Title Z-A'),
               ('status_asc', 'Not done first'), ('status_desc', 'Done first')]
STATUS_LABELS = [('all', 'All'), ('done', 'Done'), ('not_done', 'Not done')]


def parse_query(value):
    return (value or '').strip()[:QUERY_MAX]


def parse_status(value):
    return value if value in STATUS_FILTERS else 'all'


def parse_sort(value):
    return value if value in SORTS else DEFAULT_SORT


def parse_page(value):
    try:
        page = int(value)
    except (TypeError, ValueError):
        return 1
    return page if page >= 1 else 1


def list_state(source=None):
    """Non-default list params (q, status, sort, page), parsed safely from a mapping.

    Used as **kwargs for url_for so links and redirects keep the list view.
    """
    source = request.args if source is None else source
    state = {
        'q': parse_query(source.get('q')),
        'status': parse_status(source.get('status')),
        'sort': parse_sort(source.get('sort')),
        'page': parse_page(source.get('page')),
    }
    defaults = {'q': '', 'status': 'all', 'sort': DEFAULT_SORT, 'page': 1}
    return {k: v for k, v in state.items() if v != defaults[k]}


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
    q = parse_query(request.args.get('q'))
    status = parse_status(request.args.get('status'))
    sort = parse_sort(request.args.get('sort'))
    page = parse_page(request.args.get('page'))

    query = Entry.query
    if q:
        escaped = q.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
        pattern = '%' + escaped + '%'
        query = query.filter(or_(Entry.title.ilike(pattern, escape='\\'),
                                 Entry.description.ilike(pattern, escape='\\')))
    if status == 'done':
        query = query.filter(Entry.status.is_(True))
    elif status == 'not_done':
        query = query.filter(Entry.status.is_(False))

    total = query.count()
    total_pages = max(1, ceil(total / PAGE_SIZE))
    page = min(page, total_pages)  # out-of-range pages clamp to the last page
    entries = (query.order_by(*SORTS[sort]())
               .limit(PAGE_SIZE).offset((page - 1) * PAGE_SIZE).all())

    filters_active = bool(q) or status != 'all'
    has_entries = total > 0 if not filters_active else Entry.query.first() is not None
    state = list_state({'q': q, 'status': status, 'sort': sort, 'page': page})
    return render_template('index.html', entries=entries, q=q, status=status, sort=sort,
                           page=page, total=total, total_pages=total_pages,
                           filters_active=filters_active, has_entries=has_entries, state=state,
                           sort_options=SORT_LABELS, status_options=STATUS_LABELS)

@app.route('/index')
def index_alias():
    return redirect(url_for('index'))

@app.route('/entries/new')
def new_entry():
    state = list_state()
    return render_template('entry_form.html', heading='Create entry', submit_label='Create',
                           form_action=url_for('create_entry', **state), values={}, errors={},
                           state=state)

@app.route('/entries', methods=['POST'])
def create_entry():
    values, errors = read_entry_request()
    if errors and wants_json_response():
        return validation_error_response(errors)
    if errors:
        state = list_state()
        return render_template('entry_form.html', heading='Create entry', submit_label='Create',
                               form_action=url_for('create_entry', **state), values=values,
                               errors=errors, state=state)
    entry = Entry(title=values['title'], description=values['description'])
    if request.is_json:
        entry.status = values.get('status', False)
    db.session.add(entry)
    db.session.commit()
    if wants_json_response():
        return jsonify(entry_json(entry)), 201
    flash('Entry created.', 'success')
    return redirect(url_for('index', **list_state()))

@app.route('/add', methods=['POST'])
def add():
    if request.is_json:
        return create_entry()
    return redirect(url_for('create_entry'), code=307)

@app.route('/entries/<int:id>/edit')
def edit_entry(id):
    entry = Entry.query.get_or_404(id)
    state = list_state()
    return render_template('entry_form.html', heading='Edit entry', submit_label='Update',
                           form_action=url_for('update_entry', id=entry.id, **state),
                           values={'title': entry.title, 'description': entry.description},
                           errors={}, state=state)

@app.route('/entries/<int:id>', methods=['POST'])
def update_entry(id):
    entry = Entry.query.get_or_404(id)
    values, errors = read_entry_request()
    if errors and wants_json_response():
        return validation_error_response(errors)
    if errors:
        state = list_state()
        return render_template('entry_form.html', heading='Edit entry', submit_label='Update',
                               form_action=url_for('update_entry', id=entry.id, **state),
                               values=values, errors=errors, state=state)
    entry.title = values['title']
    entry.description = values['description']
    if request.is_json and 'status' in values:
        entry.status = values['status']
    db.session.commit()
    if wants_json_response():
        return jsonify(entry_json(entry))
    flash('Entry updated.', 'success')
    return redirect(url_for('index', **list_state()))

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
    return render_template('entry_delete_confirm.html', entry=entry, state=list_state())

@app.route('/entries/<int:id>/delete', methods=['POST'])
def delete_entry(id):
    entry = Entry.query.get_or_404(id)
    db.session.delete(entry)
    db.session.commit()
    flash('Entry deleted.', 'success')
    return redirect(url_for('index', **list_state()))

@app.route('/delete/<int:id>')
def delete(id):
    return redirect(url_for('confirm_delete_entry', id=id))

@app.route('/entries/<int:id>/toggle', methods=['POST'])
def toggle_entry(id):
    entry = Entry.query.get_or_404(id)
    entry.status = not entry.status
    db.session.commit()
    flash('Entry marked as done.' if entry.status else 'Entry marked as not done.', 'success')
    return redirect(url_for('index', **list_state()))

@app.route('/turn/<int:id>')
def turn(id):
    return redirect(url_for('index'))

