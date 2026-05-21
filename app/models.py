import json

from . import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    """Модель пользователя"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Отношения
    favorite_recipes = db.relationship('FavoriteRecipe', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return '<User {}>'.format(self.username)


class Recipe(db.Model):
    """Модель рецепта"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    ingredients = db.Column(db.String(2000), nullable=False)  # JSON или список
    instructions = db.Column(db.Text)
    difficulty = db.Column(db.String(20))  # Easy, Medium, Hard
    time_minutes = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Отношения
    favorite_recipes = db.relationship('FavoriteRecipe', backref='recipe', lazy=True, cascade='all, delete-orphan')

    @property
    def ingredients_list(self):
        """Возвращает список ингредиентов, сохранённых в JSON или в строке."""
        if isinstance(self.ingredients, list):
            return [ing for ing in self.ingredients if isinstance(ing, str) and ing.strip()]

        if not self.ingredients:
            return []

        try:
            parsed = json.loads(self.ingredients)
            if isinstance(parsed, list):
                return [ing for ing in parsed if isinstance(ing, str) and ing.strip()]
        except (json.JSONDecodeError, TypeError):
            pass

        return [ing.strip() for ing in str(self.ingredients).split(',') if ing.strip()]

    def __repr__(self):
        return f'<Recipe {self.name}>'


class FavoriteRecipe(db.Model):
    """Модель избранных рецептов пользователя"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipe.id'), nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<FavoriteRecipe user_id={self.user_id} recipe_id={self.recipe_id}>'
