from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from daytoday.models import Todo


class TodoSecurityTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='todo_user1', password='password123')
        self.user2 = User.objects.create_user(username='todo_user2', password='password123')
        self.todo1 = Todo.objects.create(title='User 1 Task', user=self.user1)

    def test_idor_other_user_cannot_update_todo(self):
        self.client.login(username='todo_user2', password='password123')
        url = reverse('daytoday:todo_update', kwargs={'pk': self.todo1.pk})
        res = self.client.get(url)
        self.assertEqual(res.status_code, 404)
        res_post = self.client.post(url, {'title': 'Hacked'})
        self.assertEqual(res_post.status_code, 404)
        self.todo1.refresh_from_db()
        self.assertEqual(self.todo1.title, 'User 1 Task')

    def test_signup_cannot_escalate_privileges(self):
        res = self.client.post(
            reverse('daytoday:signup'),
            {
                'username': 'newuser',
                'password': 'StrongPassword123!',
                'password2': 'StrongPassword123!',
                'is_staff': 'true',
                'is_superuser': 'true',
            },
        )
        # UserCreationForm uses password1/password2; even with valid password1/password2, privileges stay False
        res = self.client.post(
            reverse('daytoday:signup'),
            {
                'username': 'newuser2',
                'password1': 'StrongPassword123!',
                'password2': 'StrongPassword123!',
                'is_staff': 'true',
                'is_superuser': 'true',
            },
        )
        self.assertEqual(res.status_code, 302)
        created = User.objects.get(username='newuser2')
        self.assertFalse(created.is_staff)
        self.assertFalse(created.is_superuser)
