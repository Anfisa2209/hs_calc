from flask import Flask, render_template, request, jsonify, redirect, flash

from forms.calculation_form import CalculationForm
from sqlite import get_all_schemes
from tools import calculate_beams, calculate_glukhar

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
HEIGHT = 0  # оригинальная высота портала
WIDTH = 0  # оригинальная ширина портала
SELECTED_SCHEMES = []  # схемы, для которых надо вывести расчет брусков
HAS_RAIN = False  # идет ли дождь (важный параметр для брусков №4-7)
COLOR = ''
HARDWARE = ''
GLAZING = ''


@app.route('/', methods=['GET', 'POST'])
def index():
    global HEIGHT, WIDTH, HAS_RAIN, SELECTED_SCHEMES, COLOR, HARDWARE, GLAZING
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

    return render_template('enter_w_h.html', form=form, schemes_list=schemes_list)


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


@app.route('/result')
def result_beams():
    data, labor_data = calculate_beams(portal_width=WIDTH, portal_height=HEIGHT, has_rain=HAS_RAIN, hardware=HARDWARE,
                                       color=COLOR,
                                       glass_type=GLAZING,
                                       schemes=SELECTED_SCHEMES)
    return render_template('table.html', data=data, labor_data=labor_data, portal_width=WIDTH, portal_height=HEIGHT)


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

    return render_template("glukhar.html")


if __name__ == '__main__':
    app.run(debug=True)
