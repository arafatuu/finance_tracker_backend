from rest_framework import serializers
from .models import Transaction
from accounts.models import Account, Category
from accounts.serializers import CategorySummarySerializer


class TransactionSerializer(serializers.ModelSerializer):
    """
    Serializer for Transaction model
    """

    account_name = serializers.CharField(source="account.name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    category_color = serializers.CharField(source="category.color", read_only=True)
    transfer_account_name = serializers.CharField(
        source="transfer_account.name", read_only=True
    )
    tag_list = serializers.ReadOnlyField()

    class Meta:
        model = Transaction
        fields = [
            "id",
            "account",
            "account_name",
            "category",
            "category_name",
            "category_color",
            "amount",
            "description",
            "transaction_type",
            "transaction_date",
            "receipt",
            "tags",
            "tag_list",
            "notes",
            "transfer_account",
            "transfer_account_name",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_account(self, value):
        """Validate that account belongs to the user"""
        user = self.context["request"].user
        if value.user != user:
            raise serializers.ValidationError("Invalid account")
        return value

    def validate_category(self, value):
        """Validate that category belongs to the user and matches transaction type"""
        user = self.context["request"].user
        if value.user != user:
            raise serializers.ValidationError("Invalid category")

        # Check if category type matches transaction type
        transaction_type = self.initial_data.get("transaction_type")
        if (
            transaction_type in ["income", "expense"]
            and value.category_type != transaction_type
        ):
            raise serializers.ValidationError(
                f"Category must be of type '{transaction_type}'"
            )

        return value

    def validate_transfer_account(self, value):
        """Validate transfer account"""
        if value:
            user = self.context["request"].user
            if value.user != user:
                raise serializers.ValidationError("Invalid transfer account")

            # Check that it's different from the main account
            account = self.initial_data.get("account")
            if account and str(value.id) == str(account):
                raise serializers.ValidationError(
                    "Transfer account must be different from the main account"
                )

        return value

    def validate(self, attrs):
        """Cross-field validation"""
        transaction_type = attrs.get("transaction_type")
        transfer_account = attrs.get("transfer_account")

        # Transfers must have a transfer account
        if transaction_type == "transfer" and not transfer_account:
            raise serializers.ValidationError(
                "Transfer transactions must have a destination account"
            )

        # Non-transfers should not have a transfer account
        if transaction_type != "transfer" and transfer_account:
            raise serializers.ValidationError(
                "Only transfer transactions can have a destination account"
            )

        return attrs


class TransactionSummarySerializer(serializers.Serializer):
    """
    Serializer for transaction summaries
    """

    total_income = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_expense = serializers.DecimalField(max_digits=12, decimal_places=2)
    net_income = serializers.DecimalField(max_digits=12, decimal_places=2)
    transaction_count = serializers.IntegerField()


class CategorySpendingSerializer(serializers.Serializer):
    """
    Serializer for spending by category
    """

    category_name = serializers.CharField()
    category_color = serializers.CharField()
    total_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    transaction_count = serializers.IntegerField()
    percentage = serializers.DecimalField(max_digits=5, decimal_places=2)


class MonthlyTrendSerializer(serializers.Serializer):
    """
    Serializer for monthly spending trends
    """

    month = serializers.CharField()
    year = serializers.IntegerField()
    total_income = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_expense = serializers.DecimalField(max_digits=12, decimal_places=2)
    net_income = serializers.DecimalField(max_digits=12, decimal_places=2)
