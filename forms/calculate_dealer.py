from flask_wtf import FlaskForm
from wtforms import SubmitField, RadioField, IntegerField
from wtforms.validators import DataRequired, NumberRange


class CalculateDealerFrom(FlaskForm):
    width = IntegerField('Ширина', validators=[DataRequired()])
    height = IntegerField('Длина', validators=[DataRequired(message="Обязательное поле"),
                                               NumberRange(min=2100, max=3000,
                                                           message='Значение должно быть между %(min)s и %(max)s')])
    materials = RadioField("Выберите материал",
                           choices=[
                               (1, "Дуб"),
                               (2, "Сосна"),
                               (3, "Лиственница")
                           ],
                           validators=[DataRequired()])
    steklopakets = RadioField("Выберите стеклопакет",
                              choices=[
                                  (1, "40 мм закалённый"),
                                  (2, "52 мм закалённый"),
                              ],
                              validators=[DataRequired()])
    handle_color = RadioField("Выберите цвет",
                              choices=[
                                  (1, "Серебро"),
                                  (2, "Бронза"),
                                  (3, "Белый"),
                                  (4, "Коричневый")
                              ],
                              validators=[DataRequired()])
    handle_models = RadioField("Выберите модель ручки",
                               choices=[
                                   (1, "Односторонняя"),
                                   (2, "Двухсторонняя")
                               ],
                               validators=[DataRequired()])
    color = RadioField('Выберите цвет портала',
                       choices=[
                           (1, "RAL"),
                           (2, "Лесс")
                       ],
                       validators=[DataRequired()])
    montage = IntegerField("Монтаж", validators=[DataRequired()])
    portal_amount = IntegerField("Количество", validators=[DataRequired()])

    calculate = SubmitField('Рассчитать')
