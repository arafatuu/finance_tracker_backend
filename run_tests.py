"""
Django test cases for Finance Tracker API
"""

import json
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import Account, Category
from transactions.models import Transaction
from budgets.models import Budget, Goal

User = get_user_model()


class AuthenticationTestCase(TestCase):
    """Test authentication endpoints"""

    def setUp(self):
        self.client = APIClient()

    def test_user_registration(self):
        """Test user registration"""
        url = "/api/auth/register/"
        data = {
            "email": "testuser@example.com",
            "username": "testuser",
            "first_name": "Test",
            "last_name": "User",
            "password": "testpass123",
            "password_confirm": "testpass123",
        }

        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("user", response.data)
        self.assertIn("tokens", response.data)
        self.assertEqual(response.data["user"]["email"], "testuser@example.com")

    def test_user_login(self):
        """Test user login"""
        # Create user first
        user = User.objects.create_user(
            email="testuser@example.com",
            username="testuser",
            password="testpass123",
            first_name="Test",
            last_name="User",
        )

        url = "/api/auth/login/"
        data = {"email": "testuser@example.com", "password": "testpass123"}

        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("user", response.data)
        self.assertIn("tokens", response.data)


class AccountTestCase(TestCase):
    """Test account endpoints"""

    def setUp(self):
        self.user = User.objects.create_user(
            email="testuser@example.com",
            username="testuser",
            password="testpass123",
            first_name="Test",
            last_name="User",
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_create_account(self):
        """Test account creation"""
        url = "/api/accounts/"
        data = {
            "name": "Test Checking",
            "account_type": "checking",
            "balance": "1000.00",
            "currency": "USD",
            "description": "Test account",
        }

        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["name"], "Test Checking")
        self.assertEqual(Account.objects.filter(user=self.user).count(), 1)

    def test_list_accounts(self):
        """Test listing accounts"""
        # Create test account
        Account.objects.create(
            user=self.user, name="Test Account", account_type="checking", balance=500.00
        )

        url = "/api/accounts/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)


class CategoryTestCase(TestCase):
    """Test category endpoints"""

    def setUp(self):
        self.user = User.objects.create_user(
            email="testuser@example.com",
            username="testuser",
            password="testpass123",
            first_name="Test",
            last_name="User",
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_create_category(self):
        """Test category creation"""
        url = "/api/categories/"
        data = {
            "name": "Food",
            "category_type": "expense",
            "color": "#FF6B6B",
            "description": "Food expenses",
        }

        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["name"], "Food")
        self.assertEqual(Category.objects.filter(user=self.user).count(), 1)


class TransactionTestCase(TestCase):
    """Test transaction endpoints"""

    def setUp(self):
        self.user = User.objects.create_user(
            email="testuser@example.com",
            username="testuser",
            password="testpass123",
            first_name="Test",
            last_name="User",
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # Create test account and category
        self.account = Account.objects.create(
            user=self.user,
            name="Test Account",
            account_type="checking",
            balance=1000.00,
        )
        self.category = Category.objects.create(
            user=self.user, name="Food", category_type="expense"
        )

    def test_create_transaction(self):
        """Test transaction creation"""
        url = "/api/transactions/"
        data = {
            "account": self.account.id,
            "category": self.category.id,
            "amount": "50.00",
            "description": "Grocery shopping",
            "transaction_type": "expense",
            "transaction_date": "2025-11-29",
        }

        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["description"], "Grocery shopping")
        self.assertEqual(Transaction.objects.filter(user=self.user).count(), 1)


if __name__ == "__main__":
    import django
    from django.conf import settings
    from django.test.utils import get_runner

    if not settings.configured:
        import os

        os.environ["DJANGO_SETTINGS_MODULE"] = "finance_tracker.settings"
        django.setup()

    TestRunner = get_runner(settings)
    test_runner = TestRunner()
    failures = test_runner.run_tests(["__main__"])

    if failures:
        exit(1)
