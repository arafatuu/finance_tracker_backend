from rest_framework import serializers
from .models import Budget, Goal
from accounts.serializers import CategorySummarySerializer


class BudgetSerializer(serializers.ModelSerializer):
    """
    Serializer for Budget model
    """

    category_name = serializers.CharField(source="category.name", read_only=True)
    category_color = serializers.CharField(source="category.color", read_only=True)
    spent_amount = serializers.ReadOnlyField()
    remaining_amount = serializers.ReadOnlyField()
    spent_percentage = serializers.ReadOnlyField()
    is_over_budget = serializers.ReadOnlyField()
    is_alert_threshold_reached = serializers.ReadOnlyField()
    category_details = CategorySummarySerializer(source="category", read_only=True)

    class Meta:
        model = Budget
        fields = [
            "id",
            "name",
            "category",
            "category_name",
            "category_color",
            "category_details",
            "amount_limit",
            "period",
            "start_date",
            "end_date",
            "is_active",
            "alert_percentage",
            "spent_amount",
            "remaining_amount",
            "spent_percentage",
            "is_over_budget",
            "is_alert_threshold_reached",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_category(self, value):
        """Validate that category belongs to the user and is expense type"""
        user = self.context["request"].user
        if value.user != user:
            raise serializers.ValidationError("Invalid category")
        if value.category_type != "expense":
            raise serializers.ValidationError(
                "Budgets can only be created for expense categories"
            )
        return value

    def validate(self, attrs):
        """Cross-field validation"""
        start_date = attrs.get("start_date")
        end_date = attrs.get("end_date")

        if start_date and end_date and start_date >= end_date:
            raise serializers.ValidationError("End date must be after start date")

        # Check for overlapping budgets for the same category
        user = self.context["request"].user
        category = attrs.get("category")

        if category and start_date and end_date:
            overlapping_budgets = Budget.objects.filter(
                user=user,
                category=category,
                start_date__lt=end_date,
                end_date__gt=start_date,
                is_active=True,
            )

            if self.instance:
                overlapping_budgets = overlapping_budgets.exclude(pk=self.instance.pk)

            if overlapping_budgets.exists():
                raise serializers.ValidationError(
                    "A budget for this category already exists in this time period"
                )

        return attrs


class GoalSerializer(serializers.ModelSerializer):
    """
    Serializer for Goal model
    """

    progress_percentage = serializers.ReadOnlyField()
    remaining_amount = serializers.ReadOnlyField()
    days_remaining = serializers.ReadOnlyField()
    daily_savings_needed = serializers.ReadOnlyField()

    class Meta:
        model = Goal
        fields = [
            "id",
            "name",
            "description",
            "goal_type",
            "target_amount",
            "current_amount",
            "target_date",
            "is_achieved",
            "progress_percentage",
            "remaining_amount",
            "days_remaining",
            "daily_savings_needed",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, attrs):
        """Cross-field validation"""
        target_amount = attrs.get("target_amount", 0)
        current_amount = attrs.get("current_amount", 0)

        if target_amount <= 0:
            raise serializers.ValidationError("Target amount must be greater than 0")

        if current_amount < 0:
            raise serializers.ValidationError("Current amount cannot be negative")

        return attrs


class BudgetSummarySerializer(serializers.Serializer):
    """
    Serializer for budget summary dashboard
    """

    total_budgets = serializers.IntegerField()
    active_budgets = serializers.IntegerField()
    over_budget_count = serializers.IntegerField()
    alert_count = serializers.IntegerField()
    total_budget_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_spent_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_remaining_amount = serializers.DecimalField(max_digits=12, decimal_places=2)


class GoalSummarySerializer(serializers.Serializer):
    """
    Serializer for goal summary dashboard
    """

    total_goals = serializers.IntegerField()
    achieved_goals = serializers.IntegerField()
    active_goals = serializers.IntegerField()
    total_target_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_current_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    average_progress = serializers.DecimalField(max_digits=5, decimal_places=2)
