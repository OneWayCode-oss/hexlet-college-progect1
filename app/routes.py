from flask import render_template, redirect, url_for, flash, request, Blueprint, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from . import db
from .models import User, Recipe, FavoriteRecipe
from .forms import LoginForm, RegistrationForm, IngredientForm
from .services import get_recommendations

# Создание blueprints
main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__)

# ===== АУТЕНТИФИКАЦИЯ =====

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Вход в систему"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Неверное имя пользователя или пароль', 'error')
            return redirect(url_for('auth.login'))
        
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        return redirect(next_page) if next_page else redirect(url_for('main.index'))
    
    return render_template('login.html', title='Вход', form=form)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Регистрация нового пользователя"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        flash('Поздравляем! Вы успешно зарегистрировались. Теперь войдите в систему.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('register.html', title='Регистрация', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    """Выход из системы"""
    logout_user()
    flash('Вы успешно вышли из системы.', 'info')
    return redirect(url_for('main.index'))


# ===== ГЛАВНЫЕ СТРАНИЦЫ =====

@main_bp.route('/', methods=['GET', 'POST'])
@main_bp.route('/index', methods=['GET', 'POST'])
@login_required
def index():
    """Главная страница с формой ввода ингредиентов"""
    form = IngredientForm()
    recommendations = None
    ai_hint = None
    
    if form.validate_on_submit():
        ingredients_text = form.ingredients.data
        api_key = current_app.config.get('API_KEY', '')
        ingredients = [ing.strip().lower() for ing in ingredients_text.split(',')]
        result = get_recommendations(ingredients, api_key=api_key)
        recommendations = result.get('recipes', [])
        ai_hint = result.get('ai_hint')
        
        if not recommendations:
            flash('К сожалению, рецептов не найдено с такими ингредиентами.', 'info')
    
    return render_template('index.html', title='Главная', form=form, recommendations=recommendations, ai_hint=ai_hint)


@main_bp.route('/recommendations', methods=['GET', 'POST'])
@main_bp.route('/api/recommendations', methods=['GET', 'POST'])
@login_required
def get_recommendations_api():
    """API endpoint для получения рекомендаций"""
    if request.method == 'GET':
        if request.is_json:
            return jsonify({'recipes': [], 'ai_hint': None})
        return redirect(url_for('main.index'))

    data = request.get_json(silent=True) or {}
    ingredients_text = data.get('ingredients', '')
    api_key = data.get('api_key', '') or current_app.config.get('API_KEY', '')
    ingredients = [ing.strip().lower() for ing in ingredients_text.split(',')]
    result = get_recommendations(ingredients, api_key=api_key)
    return jsonify(result)


@main_bp.route('/recipe/<int:recipe_id>')
@login_required
def recipe_detail(recipe_id):
    """Подробная информация о рецепте"""
    recipe = Recipe.query.get_or_404(recipe_id)
    is_favorite = FavoriteRecipe.query.filter_by(
        user_id=current_user.id,
        recipe_id=recipe_id
    ).first() is not None
    
    return render_template('recipe_detail.html', recipe=recipe, is_favorite=is_favorite)


@main_bp.route('/favorite/add/<int:recipe_id>', methods=['POST'])
@login_required
def add_favorite(recipe_id):
    """Добавить рецепт в избранное"""
    recipe = Recipe.query.get_or_404(recipe_id)
    
    existing = FavoriteRecipe.query.filter_by(
        user_id=current_user.id,
        recipe_id=recipe_id
    ).first()
    
    if not existing:
        favorite = FavoriteRecipe(user_id=current_user.id, recipe_id=recipe_id)
        db.session.add(favorite)
        db.session.commit()
        flash(f'Рецепт "{recipe.name}" добавлен в избранное!', 'success')
    else:
        flash('Этот рецепт уже в избранном.', 'info')
    
    return redirect(url_for('main.recipe_detail', recipe_id=recipe_id))


@main_bp.route('/favorite/remove/<int:recipe_id>', methods=['POST'])
@login_required
def remove_favorite(recipe_id):
    """Удалить рецепт из избранного"""
    favorite = FavoriteRecipe.query.filter_by(
        user_id=current_user.id,
        recipe_id=recipe_id
    ).first_or_404()
    
    db.session.delete(favorite)
    db.session.commit()
    flash('Рецепт удален из избранного.', 'info')
    
    return redirect(url_for('main.recipe_detail', recipe_id=recipe_id))


@main_bp.route('/favorites')
@login_required
def favorites():
    """Страница избранных рецептов"""
    favorites = FavoriteRecipe.query.filter_by(user_id=current_user.id).all()
    recipes = [f.recipe for f in favorites]
    
    return render_template('favorites.html', recipes=recipes)
    
    flash('Рецепт удален из избранного.', 'success')
    return redirect(url_for('main.favorites'))
