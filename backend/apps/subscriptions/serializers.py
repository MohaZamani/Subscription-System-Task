from rest_framework import serializers


class CheckoutSessionSerializer(serializers.Serializer):
    plan = serializers.ChoiceField(choices=['basic', 'pro'])
    success_url = serializers.URLField()
    cancel_url = serializers.URLField()


class CheckoutSessionResponseSerializer(serializers.Serializer):
    session_id = serializers.CharField()
    checkout_url = serializers.URLField()


class BillingPortalSerializer(serializers.Serializer):
    return_url = serializers.URLField()


class BillingPortalResponseSerializer(serializers.Serializer):
    portal_url = serializers.URLField()


class ChangePlanSerializer(serializers.Serializer):
    new_plan = serializers.ChoiceField(choices=['basic', 'pro'])


class ChangePlanResponseSerializer(serializers.Serializer):
    subscription_id = serializers.CharField()
    new_plan = serializers.CharField()
    status = serializers.CharField()


class CancelSubscriptionSerializer(serializers.Serializer):
    at_period_end = serializers.BooleanField(default=True)


class CancelSubscriptionResponseSerializer(serializers.Serializer):
    status = serializers.CharField()
    cancel_at_period_end = serializers.BooleanField()


class SubscriptionDetailsSerializer(serializers.Serializer):
    id = serializers.CharField()
    status = serializers.CharField()
    current_period_start = serializers.IntegerField()
    current_period_end = serializers.IntegerField()
    cancel_at_period_end = serializers.BooleanField()
    plan = serializers.CharField()
