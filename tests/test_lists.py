import unittest

from app import app, db, User, TodoList


class TodoListRoutesTestCase(unittest.TestCase):
    def setUp(self):
        app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI='sqlite:///:memory:',
            WTF_CSRF_ENABLED=False,
        )
        self.app_context = app.app_context()
        self.app_context.push()
        db.create_all()
        self.client = app.test_client()

        self.user_a = User(username='alice')
        self.user_a.set_password('password123')
        self.user_b = User(username='bob')
        self.user_b.set_password('password123')
        db.session.add_all([self.user_a, self.user_b])
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def login(self, username, password='password123'):
        return self.client.post(
            '/login',
            data={'username': username, 'password': password},
            follow_redirects=True,
        )

    def test_unauthenticated_list_routes_redirect_to_login(self):
        for path in ('/lists/create', '/lists/1/rename', '/lists/1/delete'):
            resp = self.client.post(path, data={'title': 'Test'})
            self.assertEqual(resp.status_code, 302)
            self.assertIn('/login', resp.headers.get('Location', ''))

    def test_create_rename_delete_list_happy_path(self):
        self.login('alice')

        resp = self.client.post('/lists/create', data={'title': 'Exam prep'}, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'List created.', resp.data)
        self.assertIn(b'Exam prep', resp.data)

        todo_list = TodoList.query.filter_by(user_id=self.user_a.id).first()
        self.assertIsNotNone(todo_list)

        resp = self.client.post(f'/lists/{todo_list.id}/rename', data={'title': 'Finals prep'}, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'List renamed.', resp.data)
        self.assertEqual(db.session.get(TodoList, todo_list.id).title, 'Finals prep')

        resp = self.client.post(f'/lists/{todo_list.id}/delete', follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'List deleted.', resp.data)
        self.assertIsNone(db.session.get(TodoList, todo_list.id))

    def test_create_and_rename_reject_empty_title(self):
        self.login('alice')

        resp = self.client.post('/lists/create', data={'title': '   '}, follow_redirects=True)
        self.assertIn(b'List title cannot be empty.', resp.data)
        self.assertEqual(TodoList.query.count(), 0)

        todo_list = TodoList(title='Groceries', user_id=self.user_a.id)
        db.session.add(todo_list)
        db.session.commit()

        resp = self.client.post(f'/lists/{todo_list.id}/rename', data={'title': '   '}, follow_redirects=True)
        self.assertIn(b'List title cannot be empty.', resp.data)
        self.assertEqual(db.session.get(TodoList, todo_list.id).title, 'Groceries')

    def test_cross_user_list_access_blocked(self):
        alice_list = TodoList(title='Private list', user_id=self.user_a.id)
        db.session.add(alice_list)
        db.session.commit()

        self.login('bob')

        dash = self.client.get('/dashboard')
        self.assertNotIn(b'Private list', dash.data)

        rename_resp = self.client.post(f'/lists/{alice_list.id}/rename', data={'title': 'Hacked'})
        self.assertEqual(rename_resp.status_code, 404)
        self.assertEqual(db.session.get(TodoList, alice_list.id).title, 'Private list')

        delete_resp = self.client.post(f'/lists/{alice_list.id}/delete')
        self.assertEqual(delete_resp.status_code, 404)
        self.assertIsNotNone(db.session.get(TodoList, alice_list.id))


if __name__ == '__main__':
    unittest.main()
