# Домашнее задание к занятию "`Создание REST API на FastApi часть 2`" - `Дёмин Максим`


### Задание 1

Что нужно сделать:

Вам нужно доработать проект из предыдущего задания «Создание REST API на FastApi» часть 1:

Добавить роут POST /login . В теле запроса должен передаваться JSON с именем пользователя и паролем. Роут возвращает токен. В дальнейшем токен будет использоваться для авторизации. Срок действия токена - 48 часов. Если клиент предоставил неверный логин пароль сервис должен выдать ошибку 401.

Добавить роуты для управления пользователями:
```
GET /user/{user_id?}

POST /user

PATCH /user/{user_id}

DELETE /user/{user_id}
```
Пользователи должны принадлежать одной из следующих групп: user, admin

Права неавторизованного пользователя (клиент может токен не передавать):

Создание пользователя POST /user

Получение пользователя по id GET /user/{user_id}

Получение объявления по id GET /advertisement/{advertisement_id}

Поиск объявления по полям GET /advertisement?{query_string}

Права авторизованного пользователя с группой user:

все права неавторизованного пользователя

обновление своих данных PATCH /user/{user_id}

удаление себя DELETE /user/{user_id}

создание объявления POST /advertisement

обновление своего объявления PATCH /advertisement/{advertisement_id}

удаление своего объявления DELETE /advertisement/{advertisement_id}

Права авторизованного пользователя с группой admin:

любые действия с любыми сущностям

Если у пользователя недостаточно прав для выполнения операции, то возвращается ошибка 403

### Решение:

Запуск
```
docker compose up --build
```

Сервис будет доступен по адресу:
```
http://localhost:8000
http://localhost:8000/docs
```

Пример создания первого администратора
```
curl -X POST "http://localhost:8000/user" \
-H "Content-Type: application/json" \
-d '{
"username": "demin",
"password": "secret123",
"role": "admin"
}'
```
вывод
```
{"id":1,"username":"demin","role":"admin","created_at":"2026-03-13T17:45:13.277417"}%
```
Пример логина
```
curl -X POST "http://localhost:8000/login" \
-H "Content-Type: application/json" \
-d '{
"username": "demin",
"password": "secret123"
}'
```
вывод
```
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzczNTk2NzgzfQ.AOHl6hewUk3u69-P6Tn3RUwn6vIcvGYwREvmkdxwjOo","token_type":"bearer","expires_in":172800}%
```

Пример создания обычного пользователя
```
curl -X POST "http://localhost:8000/user" \
-H "Content-Type: application/json" \
-d '{
"username": "uzver",
"password": "123456",
"role": "user"
}'
```
вывод
```
{"id":2,"username":"uzver","role":"user","created_at":"2026-03-13T17:48:06.788387"}%
```

Пример создания объявления
```
curl -X POST "http://localhost:8000/advertisement" \
-H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIyIiwiZXhwIjoxNzczNTk2OTU0fQ.VGfHzrK0NGsjKCqfPT1Mn_M4Hvtq3MxZnv2YL_uyGVs" \
-H "Content-Type: application/json" \
-d '{
"title": "Продам совесть",
"description": "Хорошее состояние",
"price": 15000
}'
```
вывод
```
{"id":1,"title":"Продам совесть","description":"Хорошее состояние","price":15000.0,"author":"uzver","created_at":"2026-03-13T17:50:30.624492"}%
```


POST /login — получение JWT токена на 48 часов
GET /user — список пользователей, только для admin
GET /user/{user_id} — получение пользователя по id
POST /user — создание пользователя
PATCH /user/{user_id} — обновление пользователя
DELETE /user/{user_id} — удаление пользователя
POST /advertisement — создание объявления
PATCH /advertisement/{advertisement_id} — обновление объявления
DELETE /advertisement/{advertisement_id} — удаление объявления
GET /advertisement/{advertisement_id} — получение объявления по id
GET /advertisement?... — поиск объявлений

Права доступа

Неавторизованный пользователь

POST /user
GET /user/{user_id}
GET /advertisement/{advertisement_id}
GET /advertisement?{query_string}

Авторизованный пользователь с ролью user

все права неавторизованного пользователя

PATCH /user/{user_id} только для себя
DELETE /user/{user_id} только для себя
POST /advertisement
PATCH /advertisement/{advertisement_id} только для своих объявлений
DELETE /advertisement/{advertisement_id} только для своих объявлений

Авторизованный пользователь с ролью admin

любые действия с любыми сущностями
