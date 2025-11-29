from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from .models import Account, Category

User = get_user_model()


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

    def test_account_summary(self):
        """Test account summary endpoint"""
        Account.objects.create(
            user=self.user,
            name="Checking",
            account_type="checking",
            balance=1000.00,
            is_active=True,
        )
        Account.objects.create(
            user=self.user,
            name="Savings",
            account_type="savings",
            balance=2000.00,
            is_active=True,
        )

        url = "/api/accounts/summary/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_accounts"], 2)
        self.assertEqual(response.data["active_accounts"], 2)
        self.assertEqual(float(response.data["total_balance"]), 3000.00)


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

    def test_expense_categories_filter(self):
        """Test expense categories filter"""
        Category.objects.create(user=self.user, name="Food", category_type="expense")
        Category.objects.create(user=self.user, name="Salary", category_type="income")

        url = "/api/categories/expense_categories/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Food")
