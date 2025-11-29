from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Q, Count
from django.db.models.functions import TruncMonth
from datetime import datetime, timedelta
from .models import Transaction
from .serializers import (
    TransactionSerializer,
    TransactionSummarySerializer,
    CategorySpendingSerializer,
    MonthlyTrendSerializer,
)


class TransactionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Transaction CRUD operations
    """

    serializer_class = TransactionSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["account", "category", "transaction_type"]
    search_fields = ["description", "notes", "tags"]
    ordering_fields = ["transaction_date", "amount", "created_at"]
    ordering = ["-transaction_date", "-created_at"]

    def get_queryset(self):
        queryset = Transaction.objects.filter(user=self.request.user)

        # Date range filtering
        start_date = self.request.query_params.get("start_date")
        end_date = self.request.query_params.get("end_date")

        if start_date:
            queryset = queryset.filter(transaction_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(transaction_date__lte=end_date)

        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """
        Get transaction summary for a date range
        """
        queryset = self.get_queryset()

        # Calculate totals
        income_total = (
            queryset.filter(transaction_type="income").aggregate(total=Sum("amount"))[
                "total"
            ]
            or 0
        )
        expense_total = (
            queryset.filter(transaction_type="expense").aggregate(total=Sum("amount"))[
                "total"
            ]
            or 0
        )

        data = {
            "total_income": income_total,
            "total_expense": expense_total,
            "net_income": income_total - expense_total,
            "transaction_count": queryset.count(),
        }

        serializer = TransactionSummarySerializer(data)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def spending_by_category(self, request):
        """
        Get spending breakdown by category
        """
        queryset = self.get_queryset().filter(transaction_type="expense")

        # Group by category and calculate totals
        category_spending = (
            queryset.values("category__name", "category__color")
            .annotate(total_amount=Sum("amount"), transaction_count=Count("id"))
            .order_by("-total_amount")
        )

        # Calculate total for percentage calculation
        total_spending = sum(item["total_amount"] for item in category_spending)

        # Add percentage to each category
        for item in category_spending:
            if total_spending > 0:
                item["percentage"] = (item["total_amount"] / total_spending) * 100
            else:
                item["percentage"] = 0
            item["category_name"] = item.pop("category__name")
            item["category_color"] = item.pop("category__color")

        serializer = CategorySpendingSerializer(category_spending, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def monthly_trends(self, request):
        """
        Get monthly income/expense trends
        """
        # Default to last 12 months if no date range specified
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=365)

        # Override with query params if provided
        if request.query_params.get("start_date"):
            start_date = datetime.strptime(
                request.query_params.get("start_date"), "%Y-%m-%d"
            ).date()
        if request.query_params.get("end_date"):
            end_date = datetime.strptime(
                request.query_params.get("end_date"), "%Y-%m-%d"
            ).date()

        queryset = Transaction.objects.filter(
            user=request.user, transaction_date__range=[start_date, end_date]
        )

        # Group by month and transaction type
        monthly_data = (
            queryset.annotate(month=TruncMonth("transaction_date"))
            .values("month")
            .annotate(
                total_income=Sum("amount", filter=Q(transaction_type="income")),
                total_expense=Sum("amount", filter=Q(transaction_type="expense")),
            )
            .order_by("month")
        )

        # Format data
        trends = []
        for item in monthly_data:
            income = item["total_income"] or 0
            expense = item["total_expense"] or 0
            trends.append(
                {
                    "month": item["month"].strftime("%B"),
                    "year": item["month"].year,
                    "total_income": income,
                    "total_expense": expense,
                    "net_income": income - expense,
                }
            )

        serializer = MonthlyTrendSerializer(trends, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def recent(self, request):
        """
        Get recent transactions (last 10)
        """
        queryset = self.get_queryset()[:10]
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
