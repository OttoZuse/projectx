import random
import pandas as pd
from datetime import datetime, time
import argparse

# Опции условий
WEATHER_OPTIONS = ['солнечно', 'дождливо', 'снежно', 'облачно']
SEASON_OPTIONS = ['весна', 'лето', 'осень', 'зима']
LOCATION_OPTIONS = ['центр города', 'сельская местность', 'трасса', 'пригород']

# Временные интервалы (4-часовые блоки)
TIME_INTERVALS = [
    ('00:00-04:00', (time(0, 0), time(4, 0))),
    ('04:00-08:00', (time(4, 0), time(8, 0))),
    ('08:00-12:00', (time(8, 0), time(12, 0))),
    ('12:00-16:00', (time(12, 0), time(16, 0))),
    ('16:00-20:00', (time(16, 0), time(20, 0))),
    ('20:00-00:00', (time(20, 0), time(0, 0)))
]

# Класс для типа клиента
class ClientType:
    def __init__(self, name, age_range, gender_prob, solvency_factor, readiness_to_spend, behavior):
        self.name = name
        self.age_range = age_range
        self.gender_prob = gender_prob
        self.solvency_factor = solvency_factor
        self.readiness_to_spend = readiness_to_spend
        self.behavior = behavior

# Класс для клиента (портрета)
class Client:
    def __init__(self, client_type, age, gender, solvency, readiness, score, behavior):
        self.client_type = client_type
        self.age = age
        self.gender = gender
        self.solvency = solvency
        self.readiness = readiness
        self.score = score
        self.behavior = behavior

    def to_dict(self):
        return {
            'тип': self.client_type,
            'возраст': self.age,
            'пол': self.gender,
            'коэффициент платежеспособности': self.solvency,
            'готовность к тратам (баллы)': self.readiness,
            'базовый score': self.score,
            'поведение': self.behavior
        }

# Определение типов клиентов
CLIENT_TYPES = {
    'коммутер': ClientType('коммутер', (25, 45), {'м': 0.6, 'ж': 0.4}, (1.0, 1.5), (4, 7), 'спешит, фокус на топливе'),
    'дальнобойщик': ClientType('дальнобойщик', (30, 55), {'м': 0.9, 'ж': 0.1}, (0.8, 1.2), (6, 9), 'большие объемы, еда'),
    'семья': ClientType('семья', (30, 50), {'м': 0.5, 'ж': 0.5}, (1.2, 1.8), (5, 8), 'snacks для детей'),
    'турист': ClientType('турист', (20, 60), {'м': 0.5, 'ж': 0.5}, (1.0, 1.6), (7, 10), 'сувениры, карты'),
    'студент': ClientType('студент', (18, 25), {'м': 0.5, 'ж': 0.5}, (0.5, 1.0), (3, 6), 'бюджетные покупки, скидки'),
    'пенсионер': ClientType('пенсионер', (55, 75), {'м': 0.5, 'ж': 0.5}, (0.7, 1.1), (2, 5), 'необходимое, консервативно'),
    'бизнесмен': ClientType('бизнесмен', (35, 55), {'м': 0.7, 'ж': 0.3}, (1.5, 2.0), (6, 9), 'премиум, ценит время'),
    'случайный посетитель': ClientType('случайный посетитель', (20, 40), {'м': 0.5, 'ж': 0.5}, (0.9, 1.3), (4, 7), 'непостоянный, импульсивный')
}

# Корректировки вероятностей с учетом почасовых интервалов
def get_client_type_probabilities(weather, time_interval, season, location):
    probs = {ct: 1.0 / len(CLIENT_TYPES) for ct in CLIENT_TYPES}
    
    # Погода
    if weather in ['дождливо', 'снежно']:
        probs['коммутер'] += 0.15
        probs['дальнобойщик'] += 0.1
        probs['семья'] -= 0.1
        probs['турист'] -= 0.1
        probs['студент'] -= 0.05
    elif weather == 'солнечно':
        probs['семья'] += 0.1
        probs['турист'] += 0.15
        probs['студент'] += 0.05
    
    # Время (4-часовые интервалы)
    if time_interval == '00:00-04:00':
        probs['дальнобойщик'] += 0.25
        probs['случайный посетитель'] += 0.15
        probs['коммутер'] -= 0.15
        probs['семья'] -= 0.2  # Семьи почти не появляются ночью
        probs['пенсионер'] -= 0.15
        probs['бизнесмен'] -= 0.1
    elif time_interval == '04:00-08:00':
        probs['коммутер'] += 0.2
        probs['дальнобойщик'] += 0.1
        probs['семья'] -= 0.1
        probs['пенсионер'] -= 0.05
    elif time_interval == '08:00-12:00':
        probs['коммутер'] += 0.15
        probs['бизнесмен'] += 0.1
        probs['пенсионер'] += 0.05
        probs['семья'] += 0.05
    elif time_interval == '12:00-16:00':
        probs['семья'] += 0.15
        probs['турист'] += 0.1
        probs['студент'] += 0.1
    elif time_interval == '16:00-20:00':
        probs['коммутер'] += 0.2
        probs['семья'] += 0.1
        probs['бизнесмен'] += 0.1
    elif time_interval == '20:00-00:00':
        probs['случайный посетитель'] += 0.15
        probs['дальнобойщик'] += 0.15
        probs['семья'] -= 0.15
        probs['пенсионер'] -= 0.1
    
    # Сезон
    if season == 'лето':
        probs['турист'] += 0.2
        probs['семья'] += 0.1
        probs['студент'] += 0.05
    elif season == 'зима':
        probs['дальнобойщик'] += 0.1
        probs['коммутер'] -= 0.05
        probs['турист'] -= 0.1
    
    # Местоположение
    if location == 'центр города':
        probs['коммутер'] += 0.2
        probs['бизнесмен'] += 0.15
        probs['студент'] += 0.1
        probs['дальнобойщик'] -= 0.2  # Вряд ли дальнобойщик в центре
        probs['семья'] += 0.05
    elif location == 'трасса':
        probs['дальнобойщик'] += 0.25
        probs['турист'] += 0.15
        probs['случайный посетитель'] += 0.1
    elif location == 'пригород':
        probs['семья'] += 0.15
        probs['пенсионер'] += 0.1
    
    # Нормализация
    total = sum(probs.values())
    # Если сумма <= 0 (все вероятности стали <=0), вернем равномерное распределение
    if total <= 0:
        probs = {k: 1.0 / len(probs) for k in probs}
        return probs

    for key in probs:
        probs[key] = max(0.0, probs[key] / total)
    return probs

# Генерация клиента
def generate_client(weather, time_interval, season, location):
    probs = get_client_type_probabilities(weather, time_interval, season, location)
    client_type_key = random.choices(list(probs.keys()), weights=probs.values())[0]
    client_type = CLIENT_TYPES[client_type_key]
    
    age = random.randint(*client_type.age_range)
    gender = random.choices(list(client_type.gender_prob.keys()), weights=client_type.gender_prob.values())[0]
    solvency = round(random.uniform(*client_type.solvency_factor), 2)
    readiness = random.randint(*client_type.readiness_to_spend)
    score = round(readiness * solvency, 2)
    
    return Client(client_type_key, age, gender, solvency, readiness, score, client_type.behavior)

# Генерация портретов
def generate_client_portraits(n_clients, weather, time_interval, season, location):
    clients = [generate_client(weather, time_interval, season, location) for _ in range(n_clients)]
    return pd.DataFrame([client.to_dict() for client in clients])

# Класс для управления акциями
class PromotionManager:
    """Класс для управления акциями АЗС"""
    
    def __init__(self):
        self.actions = {
            'скидка на топливо': {'readiness_mult': 1.2, 'extra_prob': 0.3, 'affected_types': ['коммутер', 'дальнобойщик']},
            'бесплатный кофе': {'readiness_mult': 1.3, 'extra_prob': 0.5, 'affected_types': ['коммутер', 'семья', 'бизнесмен']},
            'акция на snacks': {'readiness_mult': 1.25, 'extra_prob': 0.4, 'affected_types': ['семья', 'турист', 'студент']},
            'скидка на сувениры': {'readiness_mult': 1.15, 'extra_prob': 0.6, 'affected_types': ['турист']},
            'персональные рекомендации': {'readiness_mult': 1.15, 'extra_prob': 0.4, 'affected_types': ['все']},
            'прогноз очередей': {'readiness_mult': 1.1, 'extra_prob': 0.2, 'affected_types': ['коммутер', 'бизнесмен']}
        }

    def get_actions(self):
        """Получить текущий словарь акций"""
        return self.actions

    def add_action(self, name, readiness_mult, extra_prob, affected_types):
        """Добавить новую акцию"""
        if name in self.actions:
            raise KeyError(f"Акция '{name}' уже существует")
        self.actions[name] = {
            'readiness_mult': float(readiness_mult),
            'extra_prob': float(extra_prob),
            'affected_types': list(affected_types)
        }

    def update_action(self, name, **kwargs):
        """Обновить существующую акцию"""
        if name not in self.actions:
            raise KeyError(f"Акция '{name}' не найдена")
        entry = self.actions[name]
        for k, v in kwargs.items():
            if k == 'readiness_mult':
                entry['readiness_mult'] = float(v)
            elif k == 'extra_prob':
                entry['extra_prob'] = float(v)
            elif k == 'affected_types':
                entry['affected_types'] = list(v)
            else:
                entry[k] = v
        self.actions[name] = entry

    def remove_action(self, name):
        """Удалить акцию"""
        if name in self.actions:
            del self.actions[name]
        else:
            raise KeyError(f"Акция '{name}' не найдена")

# Создаем глобальный экземпляр менеджера акций
promotion_manager = PromotionManager()
ACTIONS = promotion_manager.get_actions()

# Анализ поведения
def analyze_behavior_with_action(df, action):
    if action not in ACTIONS:
        raise ValueError("Неизвестная акция")
    
    action_data = ACTIONS[action]
    # Булева маска как pd.Series (надёжно при операциях с .loc)
    if action_data['affected_types'] != ['все']:
        affected = df['тип'].isin(action_data['affected_types'])
    else:
        affected = pd.Series([True] * len(df), index=df.index)

    # Создадим отдельную числовую колонку readiness (float) для корректных арифметических операций
    df['readiness с акцией'] = df['готовность к тратам (баллы)'].astype(float)
    df.loc[affected, 'readiness с акцией'] = df.loc[affected, 'readiness с акцией'] * action_data['readiness_mult']
    
    df['score с акцией'] = df['readiness с акцией'] * df['коэффициент платежеспособности']
    
    df['доп. действие'] = False
    for idx in df[affected].index:
        if random.random() < action_data['extra_prob']:
            df.at[idx, 'доп. действие'] = True
            df.at[idx, 'score с акцией'] += random.uniform(1, 3)
    
    total_score_base = float(df['базовый score'].sum())
    total_score_action = float(df['score с акцией'].sum())

    if total_score_base == 0:
        work_growth = None
    else:
        work_growth = round((total_score_action - total_score_base) / total_score_base * 100, 2)

    return {
        'общий score без акции': round(total_score_base, 2),
        'общий score с акцией': round(total_score_action, 2),
        'работоспособность (рост %)': work_growth,
        'количество доп. действий': int(df['доп. действие'].sum()),
        'средний score по типам': df.groupby('тип')['score с акцией'].mean().round(2).to_dict()
    }

# Матрица гипотез
def analyze_client_patterns(df):
    """Анализ паттернов поведения клиентов для генерации гипотез"""
    patterns = []
    
    # Анализ по типам клиентов
    for client_type in df['тип'].unique():
        type_data = df[df['тип'] == client_type]
        avg_readiness = type_data['готовность к тратам (баллы)'].mean()
        avg_solvency = type_data['коэффициент платежеспособности'].mean()
        
        # Определение основных характеристик группы
        if avg_readiness > 7:
            patterns.append({
                'тип': client_type,
                'характеристика': 'высокая готовность к тратам',
                'значение': avg_readiness
            })
        if avg_solvency > 1.3:
            patterns.append({
                'тип': client_type,
                'характеристика': 'высокая платежеспособность',
                'значение': avg_solvency
            })
            
        # Анализ времени посещения
        time_distribution = type_data.groupby('время').size()
        peak_time = time_distribution.idxmax() if not time_distribution.empty else None
        if peak_time:
            patterns.append({
                'тип': client_type,
                'характеристика': 'пиковое время',
                'значение': peak_time
            })
    
    return patterns

def generate_hypothesis_for_pattern(pattern):
    """Генерация гипотезы на основе паттерна поведения"""
    client_type = pattern['тип']
    characteristic = pattern['характеристика']
    
    # Словарь шаблонов гипотез
    hypothesis_templates = {
        'высокая готовность к тратам': {
            'гипотеза': f'Программа лояльности с накоплением баллов увеличит частоту визитов {client_type}ов',
            'фича/акция': 'программа лояльности',
            'ожидаемый рост': 20,
            'метрики': 'Частота визитов, общий score',
            'план': f'A/B тест на активных {client_type}ах, период 1 месяц'
        },
        'высокая платежеспособность': {
            'гипотеза': f'Премиальные услуги повысят средний чек {client_type}ов',
            'фича/акция': 'премиум-сервис',
            'ожидаемый рост': 15,
            'метрики': 'Средний чек, конверсия в премиум',
            'план': f'Запуск премиум-услуг для {client_type}ов с высоким средним чеком'
        },
        'пиковое время': {
            'гипотеза': f'Специальные предложения в непиковые часы перераспределят поток {client_type}ов',
            'фича/акция': 'off-peak скидки',
            'ожидаемый рост': 10,
            'метрики': 'Распределение посещений, общая выручка',
            'план': f'Тест скидок в непиковые часы для {client_type}ов'
        }
    }
    
    if characteristic in hypothesis_templates:
        template = hypothesis_templates[characteristic]
        return {
            'гипотеза': template['гипотеза'],
            'целевая группа': client_type,
            'фича/акция': template['фича/акция'],
            'ожидаемый рост score (%)': template['ожидаемый рост'],
            'план эксперимента': template['план'],
            'метрики валидации': template['метрики']
        }
    return None

def generate_hypothesis_matrix(df=None):
    """Генерация матрицы гипотез на основе анализа данных"""
    hypotheses = []
    
    # Если данные не предоставлены, возвращаем базовые гипотезы
    if df is None or len(df) == 0:
        return [
            {
                'гипотеза': 'Скидка на топливо повысит лояльность коммутеров',
                'целевая группа': 'коммутер',
                'фича/акция': 'скидка на топливо',
                'ожидаемый рост score (%)': 18,
                'план эксперимента': 'Симуляция на 1000 двойниках, A/B на 10% пользователей в интервале 08:00-12:00',
                'метрики валидации': 'Средний score, retention rate'
            },
            {
                'гипотеза': 'Бесплатный кофе увеличит траты семей',
                'целевая группа': 'семья',
                'фича/акция': 'бесплатный кофе',
                'ожидаемый рост score (%)': 25,
                'план эксперимента': 'Тест в пригороде, лето, 12:00-16:00, маппинг на реальные данные',
                'метрики валидации': '% доп. покупок, общий score'
            }
        ]
    
    # Анализируем паттерны поведения
    patterns = analyze_client_patterns(df)
    
    # Генерируем гипотезы на основе паттернов
    for pattern in patterns:
        hypothesis = generate_hypothesis_for_pattern(pattern)
        if hypothesis and hypothesis not in hypotheses:
            hypotheses.append(hypothesis)
    
    # Добавляем перекрестные гипотезы между группами
    if len(patterns) >= 2:
        cross_hypothesis = {
            'гипотеза': f'Комбинированные акции для разных групп клиентов увеличат общую выручку',
            'целевая группа': 'все',
            'фича/акция': 'комбо-акции',
            'ожидаемый рост score (%)': 15,
            'план эксперимента': 'Многофакторный тест на разных группах клиентов',
            'метрики валидации': 'Общая выручка, cross-sell коэффициент'
        }
        hypotheses.append(cross_hypothesis)
    
    return hypotheses

# Пример использования
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Генерация портретов клиентов (симуляция)')
    parser.add_argument('--n-clients', type=int, default=1000, help='Количество генерируемых клиентов')
    parser.add_argument('--weather', choices=WEATHER_OPTIONS, help='Погода (если не задано — случайно)')
    parser.add_argument('--time-interval', choices=[ti[0] for ti in TIME_INTERVALS], help='Временной интервал (если не задан — случайно)')
    parser.add_argument('--season', choices=SEASON_OPTIONS, help='Сезон (если не задан — случайно)')
    parser.add_argument('--location', choices=LOCATION_OPTIONS, help='Местоположение (если не задано — случайно)')
    parser.add_argument('--list-actions', action='store_true', help='Вывести список доступных акций и выйти')

    args = parser.parse_args()

    n_clients = args.n_clients
    weather = args.weather if args.weather else random.choice(WEATHER_OPTIONS)
    time_interval = args.time_interval if args.time_interval else random.choice([ti[0] for ti in TIME_INTERVALS])
    season = args.season if args.season else random.choice(SEASON_OPTIONS)
    location = args.location if args.location else random.choice(LOCATION_OPTIONS)

    # Опция — показать акции и выйти
    if args.list_actions:
        print('Доступные акции:')
        for name, info in promotion_manager.get_actions().items():
            print(f"- {name}: {info}")
        raise SystemExit(0)

    print(f"Условия: Погода - {weather}, Время - {time_interval}, Сезон - {season}, Местоположение - {location}")

    df = generate_client_portraits(n_clients, weather, time_interval, season, location)
    print("\nПортреты клиентов (первые 5):")
    print(df.head())
    
    action = 'прогноз очередей'
    analysis = analyze_behavior_with_action(df, action)
    print(f"\nОтчет работоспособности для '{action}':")
    print(analysis)
    
    print("\nМатрица гипотез:")
    for hyp in generate_hypothesis_matrix():
        print(hyp)