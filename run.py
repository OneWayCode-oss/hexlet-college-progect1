#!/usr/bin/env python
"""
Точка входа для приложения Flask
Рекомендация рецептов на основе ингредиентов
"""
import os
from app import create_app, db
from app.models import User, Recipe, FavoriteRecipe
from app.services import initialize_db_with_recipes

app = create_app()

@app.shell_context_processor
def make_shell_context():
    """Контекст для Flask shell"""
    return {'db': db, 'User': User, 'Recipe': Recipe, 'FavoriteRecipe': FavoriteRecipe}

if __name__ == '__main__':
    with app.app_context():
        # Инициализируем БД с примерными рецептами при первом запуске
        print("🔄 Инициализация базы данных...")
        initialize_db_with_recipes(db)
        print("✅ База данных готова")
    
    # Запускаем приложение
    port = int(os.environ.get('PORT', 8900))
    debug = os.environ.get('FLASK_ENV', 'development') == 'development'
    
    print("\n" + "="*50)
    print("🚀 Запуск приложения 'Рекомендации рецептов'")
    print("="*50)
    print(f"📌 Откройте браузер: http://127.0.0.1:{port}")
    print("🛑 Нажмите Ctrl+C для остановки\n")
    
    app.run(host='127.0.0.1', port=port, debug=debug)
