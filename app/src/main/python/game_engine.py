import ast
import builtins
import json
import os
import sys as _sys
import time as _time

_STATE_PATH = None
_STATE = None
_OUTPUT = None

def _say(*args):
    if _OUTPUT is not None:
        _OUTPUT.append(' '.join(str(x) for x in args) + '\n')
DEFAULT_STATE = {
    "money": 1200, "xp": 0, "level": 1, "player_level": 1, "food": 85, "water": 85,
    "sleep": 90, "fun": 70, "work": 60, "health": 100, "buildings": [], "completed": [],
    "hint_unlocked": False, "symbols_unlocked": False, "library_unlocked": False
}
LESSONS = [
 {"id":1,"title":"Первый запуск","topic":"print() и вывод текста","goal":"Выведи приветствие жителям своей будущей страны.","sample":"print('Добро пожаловать в цифровую республику!')\nprint('Python — мой главный инструмент.')","hint":"Используй print() для вывода двух строк.","check":"print"},
 {"id":2,"title":"Переменные президента","topic":"Переменные и типы данных","goal":"Создай переменные с названием страны, именем президента и бюджетом. Выведи их.","sample":"country = 'Кодландия'\npresident = 'Президент'\nbudget = 1200\nprint(country)\nprint(president)\nprint('Бюджет:', budget)","hint":"Присвой значения переменным, затем выведи их через print().","check":"assign"},
 {"id":3,"title":"Бюджет государства","topic":"Числа и преобразование типов","goal":"Рассчитай бюджет после дохода и расходов.","sample":"budget = 1200\nincome = 500\nexpenses = 250\nresult = int(budget + income - expenses)\nprint('Остаток бюджета:', result)","hint":"Используй переменные, арифметику и int().","check":"number"},
 {"id":4,"title":"Экономический расчёт","topic":"Арифметические операторы","goal":"Рассчитай общую прибыль трёх магазинов.","sample":"shop_one = 120\nshop_two = 180\nshop_three = 150\ntotal = shop_one + shop_two + shop_three\nprint('Общая прибыль:', total)","hint":"Сложи значения переменных с помощью +.","check":"math"},
 {"id":5,"title":"Проверка казны","topic":"Сравнения и логические выражения","goal":"Проверь, хватает ли денег на строительство за 1000 монет.","sample":"budget = 1200\nbuild_cost = 1000\ncan_build = budget >= build_cost\nprint('Можно строить:', can_build)","hint":"Используй оператор сравнения >=.","check":"compare"},
 {"id":6,"title":"Президентское решение","topic":"if / else","goal":"Если денег достаточно — разреши строительство, иначе откажи.","sample":"budget = 1200\nbuild_cost = 1000\nif budget >= build_cost:\n    print('Строительство разрешено')\nelse:\n    print('Недостаточно средств')","hint":"Используй if, условие и else.","check":"if"},
 {"id":7,"title":"План развития","topic":"Цикл for","goal":"Выведи пять задач развития города через цикл.","sample":"tasks = ['дорога', 'магазин', 'школа', 'больница', 'парк']\nfor task in tasks:\n    print('План:', task)","hint":"Создай список и пройди по нему циклом for.","check":"for"},
 {"id":8,"title":"Список построек","topic":"Списки и методы","goal":"Создай список зданий, добавь серверную и выведи список.","sample":"buildings = ['администрация', 'магазин']\nbuildings.append('серверная')\nprint('Мои здания:', buildings)","hint":"Используй список и метод append().","check":"list"},
 {"id":9,"title":"Автоматизация дохода","topic":"Функции def и return","goal":"Создай функцию расчёта дохода и вызови её.","sample":"def calculate_income(first, second, third):\n    return first + second + third\n\nincome = calculate_income(120, 180, 150)\nprint('Доход города:', income)","hint":"Определи функцию через def и верни сумму через return.","check":"function"},
 {"id":10,"title":"Первая программа государства","topic":"Полная программа: функции, условия и циклы","goal":"Напиши программу с бюджетом, проверкой строительства и планом города.","sample":"def city_report(budget, cost, plans):\n    print('Бюджет:', budget)\n    if budget >= cost:\n        print('Строительство возможно')\n    else:\n        print('Нужно накопить')\n    for plan in plans:\n        print('План:', plan)\n\ncity_report(2500, 1000, ['дорога', 'магазин', 'серверная'])","hint":"Объедини функцию, переменные, if/else и for в одну программу.","check":"capstone"}
]
BUILDINGS = {
 "shop":{"name":"Магазин","cost":700,"income":90},
 "cafe":{"name":"Кафе","cost":900,"income":120},
 "office":{"name":"Офис","cost":1400,"income":190},
 "server":{"name":"Серверная","cost":1800,"income":260},
 "factory":{"name":"Фабрика","cost":2800,"income":420}
}

def initialize(data_dir):
    global _STATE_PATH, _STATE
    _STATE_PATH = os.path.join(data_dir, "python_president_state.json")
    try:
        with open(_STATE_PATH, "r", encoding="utf-8") as f:
            saved = json.load(f)
        _STATE = dict(DEFAULT_STATE)
        _STATE.update(saved)
    except Exception:
        _STATE = dict(DEFAULT_STATE)
        _save()
    return get_state_json()

def _save():
    if _STATE_PATH and _STATE is not None:
        tmp = _STATE_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(_STATE, f, ensure_ascii=False)
        os.replace(tmp, _STATE_PATH)

def _clamp(v):
    return max(0, min(100, int(v)))

def status():
    return dict(_STATE)

def eat():
    if _STATE["money"] < 35:
        _say("Не хватает денег на еду.")
        return False
    _STATE["money"] -= 35
    _STATE["food"] = _clamp(_STATE["food"] + 35)
    _say("Президент поел. Еда +35, потрачено 35 монет.")
    return True

def drink():
    if _STATE["money"] < 15:
        _say("Не хватает денег на воду.")
        return False
    _STATE["money"] -= 15
    _STATE["water"] = _clamp(_STATE["water"] + 40)
    _say("Вода восстановлена. Потрачено 15 монет.")
    return True

def sleep():
    _STATE["sleep"] = _clamp(_STATE["sleep"] + 65)
    _STATE["health"] = _clamp(_STATE["health"] + 5)
    _say("Президент отдохнул.")
    return True

def entertain():
    if _STATE["money"] < 50:
        _say("Не хватает денег на развлечения.")
        return False
    _STATE["money"] -= 50
    _STATE["fun"] = _clamp(_STATE["fun"] + 45)
    _say("Настроение восстановлено. Потрачено 50 монет.")
    return True

def work():
    if min(_STATE["food"], _STATE["water"], _STATE["sleep"]) < 10:
        _say("Сначала восстанови еду, воду и сон.")
        return 0
    earned = 100 + len(_STATE["buildings"]) * 15 + int((_STATE["food"] + _STATE["water"] + _STATE["sleep"] + _STATE["fun"]) / 20)
    _STATE["money"] += earned
    _STATE["food"] = _clamp(_STATE["food"] - 8)
    _STATE["water"] = _clamp(_STATE["water"] - 10)
    _STATE["sleep"] = _clamp(_STATE["sleep"] - 12)
    _STATE["fun"] = _clamp(_STATE["fun"] - 5)
    _STATE["work"] = _clamp(_STATE["work"] + 20)
    _say("Рабочий день завершён. Заработано", earned, "монет.")
    return earned

def build(kind):
    if kind not in BUILDINGS:
        _say("Неизвестное здание. Доступно: " + ", ".join(BUILDINGS.keys()))
        return False
    item = BUILDINGS[kind]
    if _STATE["money"] < item["cost"]:
        _say("Недостаточно денег. Нужно:", item["cost"])
        return False
    if len(_STATE["buildings"]) >= 12:
        _say("Все участки заняты. Расширение появится в обновлении.")
        return False
    _STATE["money"] -= item["cost"]
    _STATE["buildings"].append({"kind":kind, **item})
    _say("Построено:", item["name"], "| Цена:", item["cost"], "| Доход за цикл:", item["income"])
    return True

def collect_income():
    total = sum(b["income"] for b in _STATE["buildings"])
    if not total:
        _say("Пока нет зданий, приносящих доход.")
        return 0
    _STATE["money"] += total
    _say("Городские предприятия принесли", total, "монет.")
    return total


def buy_hint():
    if _STATE.get("hint_unlocked"):
        _say("Подсказка уже куплена. Она доступна в журнале урока.")
        return True
    if _STATE["money"] < 50:
        _say("Не хватает 50 монет на подсказку.")
        return False
    _STATE["money"] -= 50
    _STATE["hint_unlocked"] = True
    level = min(max(1, int(_STATE["level"])), len(LESSONS))
    _say("Подсказка куплена за 50 монет:")
    _say(LESSONS[level - 1]["hint"])
    return True

def buy_symbols():
    if _STATE.get("symbols_unlocked"):
        _say("Справочник символов уже куплен.")
        return True
    if _STATE["money"] < 100:
        _say("Не хватает 100 монет на набор символов.")
        return False
    _STATE["money"] -= 100
    _STATE["symbols_unlocked"] = True
    _say("Набор символов куплен за 100 монет:")
    _say("() [] {} : = + - * / // % ** == != > < >= <= # , . ' \\"")
    return True

def buy_library():
    if _STATE.get("library_unlocked"):
        _say("Справочник библиотек уже куплен.")
        return True
    if _STATE["money"] < 150:
        _say("Не хватает 150 монет на справочник библиотек.")
        return False
    _STATE["money"] -= 150
    _STATE["library_unlocked"] = True
    _say("Справочник стандартных библиотек куплен за 150 монет:")
    _say("math, random, json, statistics, collections, itertools, functools, re, string, textwrap, decimal, fractions, datetime, time, uuid, calendar, heapq, bisect")
    return True

def _safe_import(name, globals=None, locals=None, fromlist=(), level=0):
    allowed = {"math","random","json","statistics","collections","itertools","functools","re","string","textwrap","decimal","fractions","datetime","uuid","calendar","heapq","bisect"}
    if name.split(".")[0] not in allowed:
        raise ImportError("Библиотека '" + name.split(".")[0] + "' пока недоступна в учебной песочнице.")
    return builtins.__import__(name, globals, locals, fromlist, level)

def _safe_builtins():
    def safe_range(*args):
        result = range(*args)
        if len(result) > 10000:
            raise ValueError("В одном цикле разрешено не более 10 000 шагов.")
        return result
    names = ["print","len","range","enumerate","zip","sum","min","max","abs","round","sorted","reversed","any","all","int","float","str","bool","list","dict","set","tuple","type","isinstance","map","filter","chr","ord","format","divmod","pow","slice","Exception","ValueError","TypeError","IndexError","KeyError","ZeroDivisionError","RuntimeError"]
    safe = {n:getattr(builtins,n) for n in names}
    safe["__import__"] = _safe_import
    safe["range"] = safe_range
    return safe

def _has(tree, cls):
    return any(isinstance(n, cls) for n in ast.walk(tree))

def _mission_passes(level, tree):
    checks = {
      1: lambda: any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="print" for n in ast.walk(tree)),
      2: lambda: _has(tree,ast.Assign) and any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="print" for n in ast.walk(tree)),
      3: lambda: _has(tree,ast.BinOp) and any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ("int","float") for n in ast.walk(tree)),
      4: lambda: _has(tree,ast.BinOp),
      5: lambda: _has(tree,ast.Compare),
      6: lambda: _has(tree,ast.If),
      7: lambda: _has(tree,ast.For) or _has(tree,ast.While),
      8: lambda: _has(tree,ast.List) and any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="append" for n in ast.walk(tree)),
      9: lambda: _has(tree,ast.FunctionDef) and _has(tree,ast.Return),
      10: lambda: _has(tree,ast.FunctionDef) and _has(tree,ast.If) and (_has(tree,ast.For) or _has(tree,ast.While))
    }
    return checks.get(level, lambda: True)()

def run_code(code):
    output = []
    def game_print(*args, sep=" ", end="\n"):
        output.append(sep.join(str(x) for x in args) + end)
    env = {"__builtins__":_safe_builtins(),"print":game_print,
           "eat":eat,"drink":drink,"sleep":sleep,"work":work,
           "entertain":entertain,"build":build,"collect_income":collect_income,
           "buy_hint":buy_hint,"buy_symbols":buy_symbols,"buy_library":buy_library,
           "status":status,"BUILDINGS":BUILDINGS}
    try:
        global _OUTPUT
        if len(code) > 12000:
            raise ValueError("Слишком длинная программа. Максимум — 12000 символов.")
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
                raise ValueError("Доступ к служебным атрибутам Python запрещён.")
            if isinstance(node, ast.Name) and node.id.startswith("__"):
                raise ValueError("Служебные имена Python запрещены.")
        deadline = _time.monotonic() + 3.0
        def _timeout_trace(frame, event, arg):
            if _time.monotonic() > deadline:
                raise TimeoutError("Превышено время выполнения: 3 секунды.")
            return _timeout_trace
        _OUTPUT = output
        _sys.settrace(_timeout_trace)
        try:
            exec(compile(tree, "<player-code>", "exec"), env, env)
        finally:
            _sys.settrace(None)
            _OUTPUT = None
        current = int(_STATE.get("level",1))
        passed = current <= len(LESSONS) and _mission_passes(current,tree)
        if passed and current not in _STATE["completed"]:
            _STATE["completed"].append(current)
            reward = 250 + current * 75
            gained_xp = 100 + current * 30
            _STATE["money"] += reward
            _STATE["xp"] += gained_xp
            _STATE["player_level"] = 1 + (_STATE["xp"] // 500)
            _STATE["level"] = min(len(LESSONS),current+1)
            output.append("\n[УРОВЕНЬ ПРОЙДЕН] +" + str(reward) + " монет, +" + str(gained_xp) + " XP. Следующий уровень открыт!\n")
        elif not passed:
            output.append("\n[ЗАДАНИЕ НЕ ЗАВЕРШЕНО] Код запустился, но нужная конструкция ещё не найдена.\n")
        for key in ("food","water","sleep","fun","work"):
            _STATE[key] = _clamp(_STATE[key]-1)
        _save()
        return json.dumps({"ok":True,"output":"".join(output),"state":_STATE,"passed":passed},ensure_ascii=False)
    except Exception as exc:
        _sys.settrace(None)
        _OUTPUT = None
        _save()
        return json.dumps({"ok":False,"output":"".join(output),"error":type(exc).__name__+": "+str(exc),"state":_STATE},ensure_ascii=False)

def get_state_json():
    return json.dumps(_STATE or DEFAULT_STATE,ensure_ascii=False)

def get_lessons_json():
    return json.dumps(LESSONS,ensure_ascii=False)
