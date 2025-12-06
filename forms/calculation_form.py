from flask_wtf import FlaskForm
from wtforms import FloatField, BooleanField, SubmitField, RadioField
from wtforms.validators import DataRequired, NumberRange


class CalculationForm(FlaskForm):
    height = FloatField(
        'Высота',
        validators=[
            DataRequired(message="Поле 'Высота' обязательно для заполнения"),
            NumberRange(min=2100, max=3000, message="Высота должна быть между %(min)s и %(max)s мм")
        ]
    )
    width = FloatField(
        'Ширина',
        validators=[
            DataRequired(message="Поле 'Ширина' обязательно для заполнения"),
            NumberRange(min=1200, max=15000, message="Ширина должна быть между %(min)s и %(max)s мм")
        ]
    )
    has_rain = BooleanField('Есть ли дождь?')

    # Новые поля
    color = RadioField(
        'Цвет:',
        choices=[
            ('RAL', 'RAL'),
            ('Лесс', 'Лесс')
        ],
        default='RAL'
    )
    hardware = RadioField(
        'Фурнитура:',
        choices=[
            ('Standard', 'Standard'),
            ('Standard+', 'Standard+')
        ],
        default='Standard'
    )
    glazing = RadioField(
        'Стеклопакет:',
        choices=[
            ('Standard', 'Standard'),
            ('Standard+', 'Standard+')
        ],
        default='Standard'
    )

    submit = SubmitField('Рассчитать')