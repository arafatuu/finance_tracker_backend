# Personal Finance Tracker

A comprehensive personal finance management system built with Django REST Framework backend and designed for Vue.js frontend integration. This application helps users track their income, expenses, budgets, and financial goals with a clean and intuitive API.

## Overview

The Personal Finance Tracker is designed to provide individuals with complete control over their financial data. Users can manage multiple accounts, categorize transactions, set budgets with alerts, and track progress toward financial goals. The system emphasizes data privacy by allowing users to maintain their own hosted instance.

## Features

### Core Functionality
- User registration and authentication with JWT tokens
- Multiple account management (checking, savings, credit cards, investments)
- Transaction tracking with categorization and tagging
- Budget creation with spending limits and alert thresholds
- Financial goal setting and progress monitoring
- Comprehensive reporting and analytics

### Technical Highlights
- RESTful API design with Django REST Framework
- JWT authentication with token refresh capabilities
- PostgreSQL database support with SQLite fallback
- CORS configuration for frontend integration
- Comprehensive API documentation with Swagger UI
- Extensive test coverage with Django test framework

## Technology Stack

### Backend
- **Framework**: Django 4.2 with Django REST Framework
- **Authentication**: JSON Web Tokens (JWT) with refresh tokens
- **Database**: PostgreSQL (production) / SQLite (development)
- **API Documentation**: drf-spectacular with Swagger UI
- **Validation**: Django serializers with custom validators

### Development Tools
- **Environment**: Python virtual environment management
- **Testing**: Django test framework with comprehensive test cases
- **CORS**: django-cors-headers for frontend integration
- **Filtering**: django-filter for advanced query capabilities

## Installation and Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Git for version control

### Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd finance_tracker_backend
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # Windows
   source venv/bin/activate     # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   - Configure .env and database

5. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser account**
   ```bash
   python manage.py createsuperuser
   ```

7. **Start development server**
   ```bash
   python manage.py runserver
   ```

The application will be available at `http://127.0.0.1:8000/`

## API Documentation

### Endpoints Overview

#### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login with JWT token
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/profile/` - Get user profile
- `PUT /api/auth/update_profile/` - Update user profile
- `POST /api/auth/change_password/` - Change password

#### Account Management
- `GET /api/accounts/` - List user accounts
- `POST /api/accounts/` - Create new account
- `GET /api/accounts/{id}/` - Retrieve account details
- `PUT /api/accounts/{id}/` - Update account
- `DELETE /api/accounts/{id}/` - Delete account
- `GET /api/accounts/summary/` - Account summary statistics

#### Categories
- `GET /api/categories/` - List categories
- `POST /api/categories/` - Create category
- `GET /api/categories/income_categories/` - Income categories only
- `GET /api/categories/expense_categories/` - Expense categories only

#### Transactions
- `GET /api/transactions/` - List transactions with filtering
- `POST /api/transactions/` - Create transaction
- `GET /api/transactions/{id}/` - Retrieve transaction
- `PUT /api/transactions/{id}/` - Update transaction
- `DELETE /api/transactions/{id}/` - Delete transaction
- `GET /api/transactions/summary/` - Transaction summary
- `GET /api/transactions/spending_by_category/` - Category breakdown
- `GET /api/transactions/monthly_trends/` - Monthly trends

#### Budgets and Goals
- `GET /api/budgets/` - List budgets
- `POST /api/budgets/` - Create budget
- `GET /api/budgets/summary/` - Budget overview
- `GET /api/goals/` - List financial goals
- `POST /api/goals/` - Create goal

### Interactive Documentation

Visit `http://127.0.0.1:8000/api/docs/` for interactive Swagger UI documentation where you can test all endpoints directly in the browser.

