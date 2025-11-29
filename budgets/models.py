from django.db import models
from django.conf import settings
from accounts.models import Category
from decimal import Decimal
from django.utils import timezone


class Budget(models.Model):
    """
    Budget limits for spending categories
    """

    PERIOD_CHOICES = [
        ("weekly", "Weekly"),
        ("monthly", "Monthly"),
        ("quarterly", "Quarterly"),
        ("yearly", "Yearly"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="budgets"
    )
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="budgets"
    )
    name = models.CharField(max_length=100)
    amount_limit = models.DecimalField(max_digits=10, decimal_places=2)
    period = models.CharField(max_length=10, choices=PERIOD_CHOICES, default="monthly")
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    alert_percentage = models.IntegerField(
        default=80, help_text="Alert when spending reaches this percentage"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["user", "category", "start_date"]
        ordering = ["-start_date", "category__name"]

    def __str__(self):
        return f"{self.name} - {self.amount_limit} ({self.period})"

    @property
    def spent_amount(self):
        """Calculate total spent in this budget period"""
        from transactions.models import Transaction

        spent = Transaction.objects.filter(
            user=self.user,
            category=self.category,
            transaction_type="expense",
            transaction_date__range=[self.start_date, self.end_date],
        ).aggregate(total=models.Sum("amount"))["total"] or Decimal("0.00")
        return spent

    @property
    def remaining_amount(self):
        """Calculate remaining budget amount"""
        return self.amount_limit - self.spent_amount

    @property
    def spent_percentage(self):
        """Calculate percentage of budget spent"""
        if self.amount_limit > 0:
            return min((self.spent_amount / self.amount_limit) * 100, 100)
        return 0

    @property
    def is_over_budget(self):
        """Check if budget is exceeded"""
        return self.spent_amount > self.amount_limit

    @property
    def is_alert_threshold_reached(self):
        """Check if alert threshold is reached"""
        return self.spent_percentage >= self.alert_percentage


class Goal(models.Model):
    """
    Financial savings goals
    """

    GOAL_TYPES = [
        ("savings", "Savings Goal"),
        ("debt_payoff", "Debt Payoff"),
        ("investment", "Investment Goal"),
        ("purchase", "Purchase Goal"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="goals"
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    goal_type = models.CharField(max_length=20, choices=GOAL_TYPES, default="savings")
    target_amount = models.DecimalField(max_digits=12, decimal_places=2)
    current_amount = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    target_date = models.DateField()
    is_achieved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["target_date", "name"]

    def __str__(self):
        return f"{self.name} - {self.current_amount}/{self.target_amount}"

    @property
    def progress_percentage(self):
        """Calculate progress percentage"""
        if self.target_amount > 0:
            return min((self.current_amount / self.target_amount) * 100, 100)
        return 0

    @property
    def remaining_amount(self):
        """Calculate remaining amount to reach goal"""
        return max(self.target_amount - self.current_amount, Decimal("0.00"))

    @property
    def days_remaining(self):
        """Calculate days remaining to reach target date"""
        today = timezone.now().date()
        if self.target_date > today:
            return (self.target_date - today).days
        return 0

    @property
    def daily_savings_needed(self):
        """Calculate daily savings needed to reach goal"""
        days_remaining = self.days_remaining
        if days_remaining > 0 and self.remaining_amount > 0:
            return self.remaining_amount / days_remaining
        return Decimal("0.00")

    def mark_as_achieved(self):
        """Mark goal as achieved"""
        self.is_achieved = True
        self.save()
