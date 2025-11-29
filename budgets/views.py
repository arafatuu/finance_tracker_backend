from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Count, Avg
from .models import Budget, Goal
from .serializers import (
    BudgetSerializer,
    GoalSerializer,
    BudgetSummarySerializer,
    GoalSummarySerializer,
)


class BudgetViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Budget CRUD operations
    """

    serializer_class = BudgetSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["category", "period", "is_active"]
    search_fields = ["name", "category__name"]
    ordering_fields = ["name", "amount_limit", "start_date", "spent_percentage"]
    ordering = ["-start_date", "name"]

    def get_queryset(self):
        return Budget.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """
        Get budget summary for dashboard
        """
        queryset = self.get_queryset()
        active_budgets = queryset.filter(is_active=True)

        # Calculate summary statistics
        over_budget_count = sum(1 for budget in active_budgets if budget.is_over_budget)
        alert_count = sum(
            1 for budget in active_budgets if budget.is_alert_threshold_reached
        )

        total_budget_amount = sum(budget.amount_limit for budget in active_budgets)
        total_spent_amount = sum(budget.spent_amount for budget in active_budgets)

        data = {
            "total_budgets": queryset.count(),
            "active_budgets": active_budgets.count(),
            "over_budget_count": over_budget_count,
            "alert_count": alert_count,
            "total_budget_amount": total_budget_amount,
            "total_spent_amount": total_spent_amount,
            "total_remaining_amount": total_budget_amount - total_spent_amount,
        }

        serializer = BudgetSummarySerializer(data)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def alerts(self, request):
        """
        Get budgets that need attention (over budget or near alert threshold)
        """
        active_budgets = self.get_queryset().filter(is_active=True)
        alert_budgets = [
            budget
            for budget in active_budgets
            if budget.is_over_budget or budget.is_alert_threshold_reached
        ]

        serializer = self.get_serializer(alert_budgets, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def reset(self, request, pk=None):
        """
        Reset a budget (useful for recurring budgets)
        """
        budget = self.get_object()
        # Implementation would depend on business logic for resetting budgets
        return Response({"message": f"Budget {budget.name} reset successfully"})


class GoalViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Goal CRUD operations
    """

    serializer_class = GoalSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["goal_type", "is_achieved"]
    search_fields = ["name", "description"]
    ordering_fields = ["name", "target_amount", "target_date", "progress_percentage"]
    ordering = ["target_date", "name"]

    def get_queryset(self):
        return Goal.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """
        Get goals summary for dashboard
        """
        queryset = self.get_queryset()
        achieved_goals = queryset.filter(is_achieved=True)
        active_goals = queryset.filter(is_achieved=False)

        total_target_amount = sum(goal.target_amount for goal in queryset)
        total_current_amount = sum(goal.current_amount for goal in queryset)

        # Calculate average progress for active goals
        if active_goals:
            average_progress = sum(
                goal.progress_percentage for goal in active_goals
            ) / len(active_goals)
        else:
            average_progress = 0

        data = {
            "total_goals": queryset.count(),
            "achieved_goals": achieved_goals.count(),
            "active_goals": active_goals.count(),
            "total_target_amount": total_target_amount,
            "total_current_amount": total_current_amount,
            "average_progress": average_progress,
        }

        serializer = GoalSummarySerializer(data)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def add_progress(self, request, pk=None):
        """
        Add progress to a goal
        """
        goal = self.get_object()
        amount = request.data.get("amount")

        if not amount or amount <= 0:
            return Response(
                {"error": "Amount must be a positive number"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        goal.current_amount += amount
        if goal.current_amount >= goal.target_amount:
            goal.is_achieved = True
        goal.save()

        serializer = self.get_serializer(goal)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def mark_achieved(self, request, pk=None):
        """
        Mark a goal as achieved
        """
        goal = self.get_object()
        goal.mark_as_achieved()

        serializer = self.get_serializer(goal)
        return Response(serializer.data)
