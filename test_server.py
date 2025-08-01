from flask import Flask, request, jsonify
import random
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# Создаем метрику для подсчета запросов
request_counter = Counter('flask_http_request_total', 'Total number of HTTP requests', ['method', 'path', 'status'])


issues = {}    # Наша база данных  я зыбыл как нызвается этот тип хэш таблицей буду зваьть

# Эндпоинт для метрик
@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}


# 1. Create
@app.route('/rest/api/2/issue/', methods=['POST'])
def create_issue():

    data = request.get_json() # Получаем тело запроса

    # Валидация: проверяем, есть ли поля и обязательный summary
    #Тут я храню ошибки от обязательных полей
    errors = {}
    # я написал тут 3 исключения
    if not data:
        errors['data'] = "No data provided"
    elif 'fields' not in data:
        errors['fields'] = "Field 'fields' is required"
    else:
        fields = data['fields']
        if not isinstance(fields, dict):
            errors['fields'] = "Field 'fields' must be an object"
        else:
            if 'summary' not in fields:
                errors['summary'] = "Field 'summary' is required"
            if 'description' not in fields:
                errors['description'] = "Field 'description' is required"
            if 'issuetype' not in fields:
                errors['issuetype'] = "Field 'issuetype' is required"

    # вывод ошибок
    if errors:
        return jsonify({"errorMessages": [], "errors": errors}), 400




    # Генерирую случайный id для задачи и проверяем чтоб он не повторялся
    issue_id = random.randint(100000, 999999)
    while issue_id in issues:
        issue_id = 10003#random.randint(100000, 999999)


    issues[issue_id] = data['fields']  # Сохраняем поля задачи


    response = {                           # Формируем ответ
        'id': str(issue_id),
        'key': f'TEST-{issue_id}',
        'self': f'http://localhost:8088/rest/api/2/issue/{issue_id}'
    }
    return jsonify(response), 201  # 201 - Created


# 2. Get
@app.route('/rest/api/2/issue/<issue_id>', methods=['GET'])
def get_issue(issue_id):
    # Преобразуем ID из строки в число
    try:
        issue_id = int(issue_id)
    except ValueError:
        return jsonify({'Ошибка': 'Неправильный issue ID'}), 400


    if issue_id not in issues:                       # Проверяем, существует ли задача
        return jsonify({'Ошибка': 'Задачи с таким номером нет'}), 404

    # Это ответ
    response = {
        'id': str(issue_id),
        'key': f'TEST-{issue_id}',
        'fields': issues[issue_id],
        'self': f'http://localhost:8088/rest/api/2/issue/{issue_id}'
    }
    return jsonify(response), 200


# 3. Update
@app.route('/rest/api/2/issue/<issue_id>', methods=['PUT'])
def update_issue(issue_id):
    # Преобразуем ID из строки в число
    try:
        issue_id = int(issue_id)
    except ValueError:
        return jsonify({'Ошибка': 'Неправильный issue ID'}), 400


    if issue_id not in issues:                    # Проверка на существование задачи
        return jsonify({'Ошибка': 'Задачи с таким номером нет'}), 404


    data = request.get_json()        # Получаем новые данные
    if not data or 'fields' not in data:
        return jsonify({'Ошибка': 'Нужно указать поля'}), 400


    issues[issue_id] = data['fields']


    return jsonify({'id': str(issue_id), 'сообщение': 'Задача обновлена'}), 204       # Возвращаем ответ с кодом 204


# 4. Delete
@app.route('/rest/api/2/issue/<issue_id>', methods=['DELETE'])
def delete_issue(issue_id):
    # Преобразуем ID из строки в число
    try:
        issue_id = int(issue_id)
    except ValueError:
        return jsonify({'Ошибка': 'Неправильный issue ID'}), 400

    # тут также проверям существут ли задача
    if issue_id not in issues:
        return jsonify({'Ошибка': 'Задачи с таким номером нет'}), 404


    del issues[issue_id]     # Удаление задачи
    return '', 204  # 204 - No Content




if __name__ == '__main__':
    app.run(port=8089, debug=True)