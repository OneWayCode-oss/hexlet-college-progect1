"""
Сервис для работы с рецептами и рекомендациями
"""
import json
import urllib.request
import urllib.error
from .models import Recipe

# Базовая база рецептов (можно расширить или загружать из БД)
RECIPES_DATABASE = [
    {
        'name': 'Помидорный суп',
        'description': 'Простой и вкусный суп из помидоров',
        'ingredients': ['помидоры', 'лук', 'чеснок', 'соль', 'перец', 'вода'],
        'instructions': '1. Нарежьте помидоры и лук\n2. Обжарьте лук и чеснок\n3. Добавьте помидоры\n4. Варите 20 минут\n5. Приправьте солью и перцем',
        'difficulty': 'Easy',
        'time_minutes': 30
    },
    {
        'name': 'Картофель по-деревенски',
        'description': 'Хрустящий картофель с луком и специями',
        'ingredients': ['картофель', 'лук', 'масло', 'соль', 'перец', 'чеснок'],
        'instructions': '1. Нарежьте картофель кубиками\n2. Обжарьте в масле\n3. Добавьте лук и чеснок\n4. Готовьте 20 минут\n5. Приправьте солью и перцем',
        'difficulty': 'Easy',
        'time_minutes': 25
    },
    {
        'name': 'Борщ',
        'description': 'Традиционный украинский борщ',
        'ingredients': ['свекла', 'капуста', 'говядина', 'картофель', 'помидоры', 'лук', 'чеснок', 'соль', 'перец'],
        'instructions': '1. Сварите говядину\n2. Нарежьте свеклу, капусту, картофель\n3. Добавьте в бульон\n4. Варите 40 минут\n5. Приправьте солью и перцем',
        'difficulty': 'Medium',
        'time_minutes': 60
    },
    {
        'name': 'Паста с томатным соусом',
        'description': 'Классическая итальянская паста',
        'ingredients': ['макаронные изделия', 'помидоры', 'чеснок', 'оливковое масло', 'базилик', 'соль', 'перец'],
        'instructions': '1. Сварите пасту\n2. Обжарьте чеснок\n3. Добавьте помидоры\n4. Варите 15 минут\n5. Смешайте с пастой',
        'difficulty': 'Easy',
        'time_minutes': 25
    },
    {
        'name': 'Омлет',
        'description': 'Простой и быстрый омлет',
        'ingredients': ['яйца', 'масло', 'соль', 'перец'],
        'instructions': '1. Взбейте яйца\n2. Нагрейте масло на сковороде\n3. Вылейте яйца\n4. Жарьте 3-5 минут',
        'difficulty': 'Easy',
        'time_minutes': 10
    },
    {
        'name': 'Плов',
        'description': 'Восточное блюдо из риса с мясом',
        'ingredients': ['рис', 'мясо', 'морковь', 'лук', 'чеснок', 'специи', 'масло', 'вода'],
        'instructions': '1. Обжарьте мясо\n2. Добавьте лук и морковь\n3. Влейте рис\n4. Варите в бульоне\n5. Подавайте горячим',
        'difficulty': 'Medium',
        'time_minutes': 45
    },
    {
        'name': 'Салат Цезарь',
        'description': 'Классический салат с курицей',
        'ingredients': ['курица', 'листья салата', 'сыр пармезан', 'помидоры', 'оливковое масло', 'соль', 'перец'],
        'instructions': '1. Пожарьте курицу\n2. Разложите листья салата\n3. Нарежьте курицу и помидоры\n4. Добавьте сыр\n5. Заправьте маслом',
        'difficulty': 'Easy',
        'time_minutes': 20
    },
    {
        'name': 'Пюре картофельное',
        'description': 'Гарнир из картофеля',
        'ingredients': ['картофель', 'масло', 'молоко', 'соль', 'перец'],
        'instructions': '1. Сварите картофель\n2. Слейте воду\n3. Разомните картофель\n4. Добавьте масло и молоко\n5. Приправьте солью и перцем',
        'difficulty': 'Easy',
        'time_minutes': 25
    },
]


def get_recommendations(user_ingredients: list, api_key: str = None, limit: int = 10) -> dict:
    """
    Получает рекомендации рецептов на основе ингредиентов пользователя
    и дополнительные AI-подсказки при наличии OpenRouter API ключа.
    
    Args:
        user_ingredients: Список ингредиентов пользователя
        api_key: Ключ OpenRouter для получения AI-подсказки (опционально)
        limit: Максимальное количество рецептов
    
    Returns:
        Словарь с рекомендованными рецептами и AI-подсказкой
    """
    from . import db
    
    # Нормализуем введенные ингредиенты
    user_ingredients = [ing.strip().lower() for ing in user_ingredients if ing.strip()]
    
    if not user_ingredients:
        return {'recipes': [], 'ai_hint': None}
    
    # Сначала проверяем, есть ли рецепты в БД, если нет - инициализируем
    if Recipe.query.count() == 0:
        initialize_db_with_recipes(db)
    
    recommendations = []
    all_recipes = Recipe.query.all()
    
    for recipe in all_recipes:
        recipe_ingredients = parse_ingredients(recipe.ingredients)
        
        matches = sum(1 for user_ing in user_ingredients 
                     if any(user_ing in recipe_ing or recipe_ing in user_ing 
                           for recipe_ing in recipe_ingredients))
        
        if matches > 0:
            match_percentage = (matches / len(recipe_ingredients)) * 100 if recipe_ingredients else 0
            
            recommendations.append({
                'id': recipe.id,
                'name': recipe.name,
                'description': recipe.description,
                'ingredients': recipe_ingredients,
                'instructions': recipe.instructions,
                'difficulty': recipe.difficulty,
                'time_minutes': recipe.time_minutes,
                'match_percentage': round(match_percentage, 1),
                'matches': matches,
                'source': 'local'
            })
    
    recommendations.sort(key=lambda x: (-x['matches'], -x['match_percentage']))
    
    ai_hint = None
    if api_key:
        ai_hint = get_ai_hint(user_ingredients, api_key)
    
    return {'recipes': recommendations[:limit], 'ai_hint': ai_hint}


def parse_ingredients(ingredients_str):
    """
    Парсить строку ингредиентов в список
    
    Args:
        ingredients_str: строка с ингредиентами (может быть JSON или текст)
    
    Returns:
        Список ингредиентов в нижнем регистре
    """
    try:
        # Пытаемся распарсить как JSON
        if isinstance(ingredients_str, str) and ingredients_str.startswith('['):
            ingredients = json.loads(ingredients_str)
        else:
            # Иначе разбиваем по запятым
            ingredients = [ing.strip() for ing in ingredients_str.split(',')]
    except (json.JSONDecodeError, AttributeError):
        ingredients = []
    
    # Преобразуем в нижний регистр и удаляем пустые
    return [ing.lower().strip() for ing in ingredients if ing.strip()]


def get_ai_hint(user_ingredients, api_key: str):
    """Запрашивает краткую рекомендацию на OpenRouter на основе введённых ингредиентов."""
    if not api_key:
        return None

    prompt = (
        'Ты помощник по приготовлению еды. Пользователь указал ингредиенты: ' +
        ', '.join(user_ingredients) +
        '. Предложи 2-3 варианта блюд, которые можно приготовить из этих ингредиентов, и дай краткий совет ' 
        'по сочетанию и приготовлению. Отвечай на русском, кратко и ясно.'
    )

    payload = json.dumps({
        'model': 'gpt-4o-mini',
        'messages': [
            {'role': 'system', 'content': 'You are a helpful cooking assistant.'},
            {'role': 'user', 'content': prompt}
        ],
        'temperature': 0.8,
        'max_tokens': 220,
        'top_p': 0.9
    }).encode('utf-8')

    request = urllib.request.Request(
        'https://api.openrouter.ai/v1/chat/completions',
        data=payload,
        headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        },
        method='POST'
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
            choice = result.get('choices', [{}])[0]
            message = choice.get('message') or {}
            return message.get('content', '').strip() or None
    except urllib.error.HTTPError as exc:
        try:
            error_body = exc.read().decode('utf-8')
        except Exception:
            error_body = str(exc)
        return f'AI-сервис вернул ошибку: {error_body}'
    except Exception as exc:
        return f'AI-сервис недоступен: {str(exc)}'


def get_all_recipes() -> list:
    """Получить все рецепты"""
    return RECIPES_DATABASE


def initialize_db_with_recipes(db):
    """Инициализирует БД стандартными рецептами"""
    from .models import Recipe
    
    # Проверяем, есть ли уже рецепты
    if Recipe.query.first():
        return
    
    for recipe_data in RECIPES_DATABASE:
        recipe = Recipe(
            name=recipe_data['name'],
            description=recipe_data['description'],
            ingredients=json.dumps(recipe_data['ingredients']),
            instructions=recipe_data['instructions'],
            difficulty=recipe_data['difficulty'],
            time_minutes=recipe_data['time_minutes']
        )
        db.session.add(recipe)
    
    db.session.commit()
