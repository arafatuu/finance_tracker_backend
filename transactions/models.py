from django.db import models
from django.conf import settings
from accounts.models import Account, Category


class Transaction(models.Model):
    """
    Financial transactions (income, expenses, transfers)
    """

    TRANSACTION_TYPES = [
        ("income", "Income"),
        ("expense", "Expense"),
        ("transfer", "Transfer"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="transactions"
    )
    account = models.ForeignKey(
        Account, on_delete=models.CASCADE, related_name="transactions"
    )
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="transactions"
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=200)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    transaction_date = models.DateField()
    receipt = models.FileField(upload_to="receipts/%Y/%m/", null=True, blank=True)
    tags = models.CharField(
        max_length=200, blank=True, help_text="Comma-separated tags"
    )
    notes = models.TextField(blank=True)

    # Transfer specific fields
    transfer_account = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="transfer_transactions",
        help_text="Destination account for transfers",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-transaction_date", "-created_at"]
        indexes = [
            models.Index(fields=["-transaction_date"]),
            models.Index(fields=["user", "transaction_type"]),
            models.Index(fields=["account", "transaction_date"]),
        ]

    def __str__(self):
        return (
            f"{self.get_transaction_type_display()}: {self.amount} - {self.description}"
        )

    def clean(self):
        from django.core.exceptions import ValidationError

        # Validate that transfer transactions have a transfer_account
        if self.transaction_type == "transfer" and not self.transfer_account:
            raise ValidationError(
                "Transfer transactions must have a destination account"
            )

        # Validate that category type matches transaction type
        if self.category and self.transaction_type in ["income", "expense"]:
            if self.category.category_type != self.transaction_type:
                raise ValidationError(f"Category type must match transaction type")

    @property
    def tag_list(self):
        """Return tags as a list"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(",") if tag.strip()]
        return []
