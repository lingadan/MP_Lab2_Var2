import requests
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom


def fetch_data():
    """Получает данные о пользователях и постах из API."""
    users_url = "https://jsonplaceholder.typicode.com/users"
    posts_url = "https://jsonplaceholder.typicode.com/posts"

    users_resp = requests.get(users_url)
    posts_resp = requests.get(posts_url)

    # Проверяем, что запросы прошли успешно
    users_resp.raise_for_status()
    posts_resp.raise_for_status()

    return users_resp.json(), posts_resp.json()


def group_posts_by_user(users, posts):
    """Группирует посты по пользователям."""
    grouped_data = {}

    # Инициализируем словарь пользователей
    for user in users:
        grouped_data[user['id']]= {
            'id': user['id'],
            'name': user['name'],
            'username': user['username'],
            'email': user['email'],
            'posts': []
        }

    # Распределяем посты по пользователям
    for post in posts:
        user_id = post['userId']
        if user_id in grouped_data:
            grouped_data[user_id]['posts'].append({
                'id': post['id'],
                'title': post['title'],
                # Убираем переносы строк для более чистого XML/JSON
                'body': post['body'].replace('\n', ' ')
            })

    # Возвращаем в виде списка
    return list(grouped_data.values())


def save_to_json(data, filename="users_posts.json"):
    """Сохраняет данные в JSON файл."""
    # Используем utf-8 для корректного отображения на Windows и Linux
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def save_to_xml(data, filename="users_posts.xml"):
    """Сохраняет данные в XML файл с красивым форматированием."""
    root = ET.Element("Users")

    for user in data:
        user_elem = ET.SubElement(root, "User", id=str(user['id']))
        ET.SubElement(user_elem, "Name").text = user['name']
        ET.SubElement(user_elem, "Username").text = user['username']
        ET.SubElement(user_elem, "Email").text = user['email']

        posts_elem = ET.SubElement(user_elem, "Posts")
        for post in user['posts']:
            post_elem = ET.SubElement(posts_elem, "Post", id=str(post['id']))
            ET.SubElement(post_elem, "Title").text = post['title']
            ET.SubElement(post_elem, "Body").text = post['body']

    # Создаем красивое форматирование для XML
    xmlstr = minidom.parseString(ET.tostring(root)).toprettyxml(indent="    ")

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(xmlstr)


def main():
    print("Получение данных с JSONPlaceholder...")
    users, posts = fetch_data()

    print("Группировка постов по пользователям...")
    grouped_data = group_posts_by_user(users, posts)

    print("Сохранение данных в JSON...")
    save_to_json(grouped_data)

    print("Сохранение данных в XML...")
    save_to_xml(grouped_data)

    print("Успешно! Файлы users_posts.json и users_posts.xml созданы.")

if __name__ == "__main__":
    main()