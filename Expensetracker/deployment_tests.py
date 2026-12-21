from django.test import TestCase
from django.contrib.auth.models import User
from expenses.models import Expense
from userincome.models import UserIncome
from django.urls import reverse
class IsolationTests(TestCase):
    def test_isolation(self):
        a=User.objects.create_user('alice',password='test-password-123')
        b=User.objects.create_user('bob',password='test-password-123')
        e=Expense.objects.create(owner=b,amount=100,description='private',category='food')
        i=UserIncome.objects.create(owner=b,amount=100,description='private',source='salary')
        self.client.force_login(a)
        self.assertEqual(self.client.get(reverse('expense-edit',args=[e.pk])).status_code,404)
        self.assertEqual(self.client.post(reverse('expense-delete',args=[e.pk])).status_code,404)
        self.assertEqual(self.client.get(reverse('income-edit',args=[i.pk])).status_code,404)
        self.assertEqual(self.client.post(reverse('income-delete',args=[i.pk])).status_code,404)
        self.assertEqual(self.client.get(reverse('expenses')).status_code,200)
