from flask_wtf import FlaskForm
from wtforms import PasswordField, SubmitField, StringField, SelectField
from wtforms.validators import DataRequired, Length


class RegisterUserForm(FlaskForm):
    name = StringField('Имя пользователя', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[
        DataRequired(),
        Length(min=6, max=32, message="Пароль должен быть от 6 до 32 символов")
    ])
    password_again = PasswordField('Повторите пароль', validators=[DataRequired()])
    user_role = SelectField('Выберите роль',
                            choices=[(1, 'Администратор'),
                                     (2, 'Столяр'),
                                     (3, 'Диллер')],
                            validators=[DataRequired()])
    submit = SubmitField('Зарегистрировать нового пользователя')
