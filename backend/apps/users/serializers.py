from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    total_amount_paid_formatted = serializers.CharField(read_only=True)
    has_active_subscription = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'username',
            'subscription_status',
            'current_plan',
            'total_amount_paid',
            'total_amount_paid_formatted',
            'has_active_subscription',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'subscription_status',
            'current_plan',
            'total_amount_paid',
            'created_at',
        ]


class UserStatsSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    email = serializers.EmailField()
    current_plan = serializers.CharField()
    current_plan_display = serializers.CharField()
    subscription_status = serializers.CharField()
    subscription_status_display = serializers.CharField()
    total_amount_paid_cents = serializers.IntegerField()
    total_amount_paid_formatted = serializers.CharField()
    has_active_subscription = serializers.BooleanField()
    member_since = serializers.DateTimeField()
