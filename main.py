from flask import Flask, render_template, request, jsonify, redirect, flash, url_for, abort
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_restful import Api

from api.users.users_resource import UsersResource, UsersListResource
from data import db_session
from data.models.users import User
from error import error_handlers

from forms.calculation_form import CalculationForm
from forms.login_form import LoginForm
from forms.register_form import RegisterUserForm
from sqlite import get_all_schemes
from tools import calculate_beams, calculate_glukhar

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

api_init = Api(app)
API_PREFIX = 'api'

error_handlers(app)

api_init.add_resource(UsersResource, f'/{API_PREFIX}/users/<int:user_id>')
api_init.add_resource(UsersListResource, f'/{API_PREFIX}/users')

login_manager = LoginManager()
login_manager.init_app(app)

HEIGHT = 0  # оригинальная высота портала
WIDTH = 0  # оригинальная ширина портала
SELECTED_SCHEMES = []  # схемы, для которых надо вывести расчет брусков
HAS_RAIN = False  # идет ли дождь (важный параметр для брусков №4-7)
COLOR = ''
HARDWARE = ''
GLAZING = ''


@login_manager.user_loader
def load_user(user_id):
    db_ses = db_session.create_session()
    return db_ses.get(User, user_id)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/')


@app.route('/', methods=['GET', 'POST'])
@login_required
def index():
    global HEIGHT, WIDTH, HAS_RAIN, SELECTED_SCHEMES, COLOR, HARDWARE, GLAZING
    if current_user.role == 3:
        abort(403)
    form = CalculationForm()
    schemes_list = get_all_schemes()

    if form.validate_on_submit():
        # Проверяем, что выбраны схемы
        selected_schemes_str = request.form.get('scheme_choices', '')
        selected_schemes = selected_schemes_str.split(',') if selected_schemes_str else []
        SELECTED_SCHEMES = [scheme for scheme in selected_schemes if scheme]

        if not SELECTED_SCHEMES:
            flash('Пожалуйста, выберите хотя бы одну схему', 'danger')
            return render_template('enter_w_h.html', form=form, schemes_list=schemes_list)

        WIDTH = form.width.data
        HEIGHT = form.height.data
        HAS_RAIN = form.has_rain.data

        # Новые параметры
        COLOR = form.color.data
        HARDWARE = form.hardware.data
        GLAZING = form.glazing.data

        # Передаем новые параметры в функцию calculate
        return redirect('/result')

    return render_template('enter_w_h.html', css_url='style.css', form=form, schemes_list=schemes_list)


@app.route('/get_schemes/<int:width>')
def get_schemes(width):
    schemes = get_all_schemes()
    filtered_schemes = [s for s in schemes if s[1] <= width <= s[2]]
    return jsonify([{
        'name': s[0],
        'min_width': s[1],
        'max_width': s[2],
        'image_url': f"/static/img/schemes/{s[0]}.png"
    } for s in filtered_schemes])


@login_required
@app.route('/result')
def result_beams():
    data, labor_data = calculate_beams(portal_width=WIDTH, portal_height=HEIGHT, has_rain=HAS_RAIN, hardware=HARDWARE,
                                       color=COLOR,
                                       glass_type=GLAZING,
                                       schemes=SELECTED_SCHEMES)
    return render_template('table.html', css_url='table.css', data=data, labor_data=labor_data, portal_width=WIDTH,
                           portal_height=HEIGHT)


@login_required
@app.route('/glukhar', methods=['POST', "GET"])
def glukhar_info():
    """
    {
        "glukhar1": {"width": 100.0, "height": 200.0, "amount": 2, "is_not_rectangle": false},
        "glukhar2": {"width": 150.0, "height": 250.0, "amount": 2, "is_not_rectangle": true},
        ...
        "material": "сосна",   # одно из: сосна, дуб, лиственница
        "color": "RAL"  # одно из: RAL, Лесс
    }
    """
    if request.method == "POST":
        glukhar_dict = {}  # словарь, где будут сохранены данные о глухарях, полученные в функции glukhar_info
        data = request.get_json()
        if not data:
            return jsonify({"error": "Missing JSON body"}), 400

        material = data.get('material')
        if material not in ('сосна', 'дуб', 'лиственница'):
            return jsonify({"error": "Material must be one of: сосна, дуб, лиственница"}), 400

        color = data.get('color')

        glukhar_dict['material'] = material
        glukhar_dict['color'] = color

        # 2. Проверяем, что все ключи имеют формат glukharN
        expected_keys = [key for key in data.keys() if key.startswith('glukhar')]
        if not expected_keys:
            return jsonify({"error": "No glukhar keys found"}), 400

        for key in expected_keys:
            item = data[key]
            # Извлекаем поля со значениями по умолчанию
            width = item.get('width', 0.0)
            height = item.get('height', 0.0)
            amount = item.get('amount', 0)
            is_not_rectangle = item.get('is_not_rectangle', False)
            if amount != 0:
                # Сохраняем в итоговый словарь
                glukhar_dict[key] = {
                    'width': width,
                    'height': height,
                    'amount': amount,
                    'is_not_rectangle': is_not_rectangle
                }
        result = calculate_glukhar(glukhar_dict)

        return result

    return render_template("glukhar.html", css_url='glukhar.css')


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    css_file = 'login.css'

    if form.validate_on_submit():
        db_sess = db_session.create_session()
        user = db_sess.query(User).filter(User.name == form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            if current_user.role != 2:
                return redirect("/dealer")
            return redirect('/')
        return render_template('login.html',
                               username_message="Неправильное имя пользователя или пароль",
                               form=form, css_url=css_file)
    return render_template('login.html', title='Авторизация', form=form, css_url=css_file)


@app.route('/dealer', methods=["GET", "POST"])
@login_required
def dealer_page():
    if current_user.role == 2:
        abort(403)
    if request.method == "POST":
        portal_dict = {}  # словарь, где будут сохранены данные о глухарях, полученные в функции glukhar_info
        data = request.get_json()
        if not data:
            return jsonify({"error": "Missing JSON body"}), 400
        return data
    return render_template('dealer.html', css_url='calculate.css')


@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html', css_url='style.css')


@app.route('/add_user', methods=['GET', 'POST'])
@login_required
def add_user():
    if current_user.role != 1:
        abort(403)
    form = RegisterUserForm()
    css_file = 'login.css'
    if form.validate_on_submit():
        if form.password.data != form.password_again.data:
            return render_template('register.html', title='Регистрация',
                                   form=form,
                                   password_message="Пароли не совпадают", css_url=css_file)
        db_sess = db_session.create_session()
        if db_sess.query(User).filter(User.name == form.name.data).first():
            return render_template('add_user.html', title='Регистрация нового пользователя',
                                   form=form,
                                   username_message="Такой пользователь уже есть, придумайте другой username",
                                   css_url=css_file)
        user = User(name=form.name.data, role=form.user_role.data)
        user.set_password(form.password.data)
        db_sess.add(user)
        db_sess.commit()
        # login_user(user)
        return redirect('/')

    return render_template('add_user.html', css_url=css_file, form=form)


def main():
    db_session.global_init('db/hs_portal.db')
    app.run(port=8080, host='127.0.0.1', debug=True)


if __name__ == '__main__':
    main()
