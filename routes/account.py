import json
from base64 import b64decode, b64encode
from uuid import uuid4

from bcrypt import gensalt, hashpw
from flask_login import login_required, current_user
from flask import redirect, flash, render_template, request, Response, g, make_response

from app import app
from models import Session, Note
from forms.image_form import ImageForm
from forms.account_form import AccountForm
from utils.profile_image import get_base64_image_blob


@app.route('/account')
@login_required
def account():
    return render_template('account.html', uuid=str(uuid4()))


@app.route('/search')
@login_required
def search():
    search_param = request.args.get('search', '')
    with Session() as session:
        personal_notes = session.query(Note).filter(
            Note.user_id == current_user.id,
            Note.text.like(f"%{search_param}%")).all()
        return render_template(
            'search.html',
            search=search_param,
            personal_notes=personal_notes,
        )


@app.route('/accounts/<int:user_id>/notes')
@login_required
def get_personal_notes(user_id: int):
    with Session() as session:
        personal_notes = session.query(Note).filter(
            Note.user_id == user_id).all()
        return render_template('personal_notes.html',
                               personal_notes=personal_notes)


@app.route('/account/image', methods=['POST'])
@login_required
def add_image():
    form = ImageForm(request.form)

    if not form.validate():
        flash(json.dumps(form.errors), 'error')
    else:
        try:
            blob = get_base64_image_blob(form.url.data)
        except (ValueError, OSError):
            flash('Invalid image URL', 'error')
            return redirect('/account')

        with Session() as session:
            current_user.profile_image = blob.encode()
            session.merge(current_user)
            session.commit()

    return redirect('/account')


@app.route('/account', methods=['POST'])
def update_account():
    form = AccountForm(request.form)

    if not form.validate():
        flash(json.dumps(form.errors), 'error')
    else:
        with Session() as session:
            filtered_values = {
                key: value
                for key, value in form.data.items()
                if value is not None and key != 'password'
            }
            current_user.__dict__.update(filtered_values)

            new_password = form.password.data
            was_password_changed = new_password is not None and new_password != filtered_values.get(
                'password_control')

            if was_password_changed:
                current_user.password = hashpw(new_password.encode(),
                                               gensalt()).decode()

            session.merge(current_user)
            session.commit()
            flash('Account updated', 'success')

    return redirect('/account')


default_preferences = {'mode': 'light'}


def encode_preferences(preferences: dict) -> str:
    return b64encode(json.dumps(preferences).encode()).decode()


def decode_preferences(raw: str) -> dict:
    try:
        data = json.loads(b64decode(raw))
    except ValueError:
        return dict(default_preferences)
    if not isinstance(data, dict) or data.get('mode') not in ('light', 'dark'):
        return dict(default_preferences)
    return {'mode': data['mode']}


def set_preferences_cookie(response: Response, preferences: dict) -> None:
    response.set_cookie('preferences',
                        encode_preferences(preferences),
                        secure=True,
                        httponly=True,
                        samesite='Lax')


@app.route('/darkmode', methods=['POST'])
def toggle_darkmode():
    response = make_response(redirect('/account'))

    preferences = dict(g.preferences)
    preferences['mode'] = 'light' if preferences['mode'] == 'dark' else 'dark'

    set_preferences_cookie(response, preferences)
    return response


@app.before_request
def before_request():
    raw = request.cookies.get('preferences')
    if raw is None:
        g.preferences = dict(default_preferences)
    else:
        g.preferences = decode_preferences(raw)


@app.after_request
def after_request(response: Response) -> Response:
    if request.cookies.get('preferences') is None:
        set_preferences_cookie(response, default_preferences)
    return response
