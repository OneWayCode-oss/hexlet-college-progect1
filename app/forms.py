from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length
from .models import User

class LoginForm(FlaskForm):
    """Форма входа"""
    username = StringField('Имя пользователя', validators=[
        DataRequired('Поле обязательно'),
        Length(min=3, max=64, message='Имя должно быть от 3 до 64 символов')
    ])
    password = PasswordField('Пароль', validators=[DataRequired('Поле обязательно')])
    remember_me = BooleanField('Помнить меня')
    submit = SubmitField('Войти')

class RegistrationForm(FlaskForm):
    """Форма регистрации"""
    username = StringField('Имя пользователя', validators=[
        DataRequired('Поле обязательно'),
        Length(min=3, max=64, message='Имя должно быть от 3 до 64 символов')
    ])
    email = StringField('Email', validators=[
        DataRequired('Поле обязательно'),
        Email('Неверный адрес электронной почты')
    ])
    password = PasswordField('Пароль', validators=[
        DataRequired('Поле обязательно'),
        Length(min=6, message='Пароль должен быть минимум 6 символов')
    ])
    password2 = PasswordField('Подтверждение пароля', validators=[
        DataRequired('Поле обязательно'),
        EqualTo('password', message='Пароли должны совпадать')
    ])
    submit = SubmitField('Зарегистрироваться')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Это имя пользователя уже занято.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Этот адрес электронной почты уже зарегистрирован.')

class IngredientForm(FlaskForm):
    """Форма для ввода ингредиентов"""
    ingredients = TextAreaField('Введите ингредиенты (через запятую)', validators=[
        DataRequired('Пожалуйста, введите хотя бы один ингредиент'),
        Length(min=2, message='Введите корректные ингредиенты')
    ], render_kw={"rows": 5, "placeholder": "Например: помидоры, картофель, лук, чеснок"})
    submit = SubmitField('Получить рекомендации')
