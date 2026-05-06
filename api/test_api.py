from requests import get, post, put, delete


def test_comments():
    # print(post('http://127.0.0.1:8080/api/users',
    #            json={'hashed_password': "qwerty1234", 'name': 'admin', 'role': 1}).json())
    print(get('http://127.0.0.1:8080/api/users').json())
    # print(put('http://127.0.0.1:8080/api/comments/1', json={'text': 'edited', 'user_id': 1, 'is_reply': False}).json())
    # print(delete('http://127.0.0.1:8080/api/comments/1').json())
    # print(post('http://127.0.0.1:8080/api/comments', json={'text': 'no such user', 'user_id': 2, 'is_reply': False}).json())


test_comments()
