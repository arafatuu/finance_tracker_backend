from rest_framework import serializers
from .models import Account, Category


class AccountSerializer(serializers.ModelSerializer):
    """
    Serializer for Account model
    """

    balance_display = serializers.SerializerMethodField()

    class Meta:
        model = Account
        fields = [
            "id",
            "name",
            "account_type",
            "balance",
            "balance_display",
            "currency",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_balance_display(self, obj):
        """Format balance with currency symbol"""
        return f"{obj.currency} {obj.balance}"

    def validate_name(self, value):
        user = self.context["request"].user
        # Check for unique name per user (excluding current instance for updates)
        queryset = Account.objects.filter(user=user, name=value)
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError(
                "An account with this name already exists"
            )
        return value


class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for Category model
    """

    subcategories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "category_type",
            "color",
            "parent",
            "subcategories",
            "description",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at", "subcategories"]

    def get_subcategories(self, obj):
        """Get subcategories for this category"""
        if obj.subcategories.exists():
            return CategorySerializer(
                obj.subcategories.all(), many=True, context=self.context
            ).data
        return []

    def validate_name(self, value):
        user = self.context["request"].user
        # Check for unique name per user (excluding current instance for updates)
        queryset = Category.objects.filter(user=user, name=value)
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError(
                "A category with this name already exists"
            )
        return value

    def validate_parent(self, value):
        """Validate parent category"""
        if value:
            user = self.context["request"].user
            if value.user != user:
                raise serializers.ValidationError("Invalid parent category")
            # Prevent circular references
            if self.instance and value == self.instance:
                raise serializers.ValidationError("Category cannot be its own parent")
        return value


class CategorySummarySerializer(serializers.ModelSerializer):
    """
    Simplified category serializer for dropdown lists
    """

    class Meta:
        model = Category
        fields = ["id", "name", "category_type", "color"]
