import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"


def get_auth_token():
    """Get authentication token"""
    url = f"{BASE_URL}/auth/login/"
    data = {"email": "testuser@example.com", "password": "testpass123"}
    response = requests.post(url, json=data)
    if response.status_code == 200:
        return response.json()["tokens"]["access"]
    return None


def test_transaction_creation():
    """Test creating a transaction"""
    token = get_auth_token()
    if not token:
        print("❌ Could not get auth token")
        return

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # Get accounts and categories first
    accounts_response = requests.get(f"{BASE_URL}/accounts/", headers=headers)
    categories_response = requests.get(f"{BASE_URL}/categories/", headers=headers)

    if accounts_response.status_code == 200 and categories_response.status_code == 200:
        accounts = accounts_response.json()["results"]
        categories = categories_response.json()["results"]

        if accounts and categories:
            # Create a transaction
            transaction_data = {
                "account": accounts[0]["id"],
                "category": categories[0]["id"],
                "amount": "50.00",
                "description": "Test grocery purchase",
                "transaction_type": "expense",
                "transaction_date": "2025-11-29",
                "tags": "groceries, food, test",
            }

            response = requests.post(
                f"{BASE_URL}/transactions/", json=transaction_data, headers=headers
            )
            print(f"✅ Transaction Creation Status: {response.status_code}")
            if response.status_code == 201:
                print(f"✅ Transaction Response: {response.json()}")
                return True
            else:
                print(f"❌ Transaction Error: {response.json()}")
        else:
            print("❌ No accounts or categories found")
    else:
        print(f"❌ Could not fetch accounts or categories")

    return False


def test_transaction_summary():
    """Test transaction summary endpoint"""
    token = get_auth_token()
    if not token:
        print("❌ Could not get auth token")
        return

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    response = requests.get(f"{BASE_URL}/transactions/summary/", headers=headers)
    print(f"✅ Transaction Summary Status: {response.status_code}")
    if response.status_code == 200:
        summary = response.json()
        print(
            f"✅ Summary: Income: ${summary['total_income']}, Expense: ${summary['total_expense']}, Net: ${summary['net_income']}"
        )
        return True
    else:
        print(f"❌ Summary Error: {response.json()}")

    return False


def test_budget_creation():
    """Test creating a budget"""
    token = get_auth_token()
    if not token:
        print("❌ Could not get auth token")
        return

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # Get categories first
    categories_response = requests.get(
        f"{BASE_URL}/categories/expense_categories/", headers=headers
    )

    if categories_response.status_code == 200:
        categories = categories_response.json()

        if categories:
            # Create a budget
            budget_data = {
                "name": "Monthly Food Budget",
                "category": categories[0]["id"],
                "amount_limit": "500.00",
                "period": "monthly",
                "start_date": "2025-11-01",
                "end_date": "2025-11-30",
                "alert_percentage": 80,
            }

            response = requests.post(
                f"{BASE_URL}/budgets/", json=budget_data, headers=headers
            )
            print(f"✅ Budget Creation Status: {response.status_code}")
            if response.status_code == 201:
                print(f"✅ Budget Response: {response.json()}")
                return True
            else:
                print(f"❌ Budget Error: {response.json()}")
        else:
            print("❌ No expense categories found")
    else:
        print(f"❌ Could not fetch categories")

    return False


def run_comprehensive_tests():
    print("=" * 60)
    print("🧪 COMPREHENSIVE API TESTING")
    print("=" * 60)

    print("\n1. Testing Transaction Creation...")
    test_transaction_creation()

    print("\n2. Testing Transaction Summary...")
    test_transaction_summary()

    print("\n3. Testing Budget Creation...")
    test_budget_creation()

    print("\n4. Testing API Documentation Access...")
    try:
        response = requests.get(f"{BASE_URL}/docs/")
        print(f"✅ API Docs Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ API Documentation is accessible")
        else:
            print("❌ API Documentation access failed")
    except Exception as e:
        print(f"❌ API Docs Error: {e}")

    print("\n" + "=" * 60)
    print("✅ COMPREHENSIVE TESTING COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    run_comprehensive_tests()
