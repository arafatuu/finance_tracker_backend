from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Account, Category
from .serializers import (
    AccountSerializer,
    CategorySerializer,
    CategorySummarySerializer,
)


class AccountViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Account CRUD operations
    """

    serializer_class = AccountSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["account_type", "is_active", "currency"]
    search_fields = ["name", "description"]
    ordering_fields = ["name", "balance", "created_at"]
    ordering = ["name"]

    def get_queryset(self):
        return Account.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """
        Get accounts summary
        """
        queryset = self.get_queryset()

        total_balance = sum(
            account.balance for account in queryset if account.is_active
        )
        accounts_by_type = {}

        for account in queryset:
            account_type = account.get_account_type_display()
            if account_type not in accounts_by_type:
                accounts_by_type[account_type] = {"count": 0, "total_balance": 0}
            accounts_by_type[account_type]["count"] += 1
            if account.is_active:
                accounts_by_type[account_type]["total_balance"] += account.balance

        return Response(
            {
                "total_accounts": queryset.count(),
                "active_accounts": queryset.filter(is_active=True).count(),
                "total_balance": total_balance,
                "accounts_by_type": accounts_by_type,
            }
        )


class CategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Category CRUD operations
    """

    serializer_class = CategorySerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["category_type", "is_active", "parent"]
    search_fields = ["name", "description"]
    ordering_fields = ["name", "created_at"]
    ordering = ["category_type", "name"]

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """
        Get categories summary for dropdowns
        """
        queryset = self.get_queryset().filter(is_active=True)
        serializer = CategorySummarySerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def income_categories(self, request):
        """
        Get only income categories
        """
        queryset = self.get_queryset().filter(category_type="income", is_active=True)
        serializer = CategorySummarySerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def expense_categories(self, request):
        """
        Get only expense categories
        """
        queryset = self.get_queryset().filter(category_type="expense", is_active=True)
        serializer = CategorySummarySerializer(queryset, many=True)
        return Response(serializer.data)
