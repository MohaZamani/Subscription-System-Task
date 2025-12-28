import logging
from typing import Dict, Any
from django.db import transaction
from apps.users.models import User
from .constants import get_plan_from_price_id

logger = logging.getLogger(__name__)


class WebhookHandlers:
    @staticmethod
    def handle_checkout_session_completed(event: Dict[str, Any]) -> None:
        session = event['data']['object']
        customer_id = session.get('customer')
        subscription_id = session.get('subscription')
        
        if not customer_id:
            logger.warning("Checkout session completed without customer ID")
            return
        
        try:
            user = User.objects.get(stripe_customer_id=customer_id)
        except User.DoesNotExist:
            logger.error(f"No user found for customer {customer_id}")
            return
        
        plan = session.get('metadata', {}).get('plan', 'basic')
        
        with transaction.atomic():
            user.stripe_subscription_id = subscription_id
            user.subscription_status = User.SubscriptionStatus.ACTIVE
            user.current_plan = plan
            user.save(update_fields=[
                'stripe_subscription_id',
                'subscription_status',
                'current_plan',
                'updated_at',
            ])
        
        logger.info(f"Checkout completed for user {user.id}, plan: {plan}")
    
    @staticmethod
    def handle_customer_subscription_created(event: Dict[str, Any]) -> None:
        subscription = event['data']['object']
        customer_id = subscription.get('customer')
        
        if not customer_id:
            return
        
        try:
            user = User.objects.get(stripe_customer_id=customer_id)
        except User.DoesNotExist:
            logger.error(f"No user found for customer {customer_id}")
            return
        
        price_id = subscription['items']['data'][0]['price']['id'] if subscription['items']['data'] else None
        plan = get_plan_from_price_id(price_id) if price_id else 'none'
        
        with transaction.atomic():
            user.stripe_subscription_id = subscription['id']
            user.subscription_status = User.SubscriptionStatus.ACTIVE
            user.current_plan = plan
            user.save(update_fields=[
                'stripe_subscription_id',
                'subscription_status',
                'current_plan',
                'updated_at',
            ])
        
        logger.info(f"Subscription created for user {user.id}")
    
    @staticmethod
    def handle_customer_subscription_updated(event: Dict[str, Any]) -> None:
        subscription = event['data']['object']
        customer_id = subscription.get('customer')
        
        if not customer_id:
            return
        
        try:
            user = User.objects.get(stripe_customer_id=customer_id)
        except User.DoesNotExist:
            logger.error(f"No user found for customer {customer_id}")
            return
        
        price_id = subscription['items']['data'][0]['price']['id'] if subscription['items']['data'] else None
        plan = get_plan_from_price_id(price_id) if price_id else user.current_plan
        
        status_mapping = {
            'active': User.SubscriptionStatus.ACTIVE,
            'past_due': User.SubscriptionStatus.PAST_DUE,
            'canceled': User.SubscriptionStatus.CANCELED,
            'unpaid': User.SubscriptionStatus.INACTIVE,
            'incomplete': User.SubscriptionStatus.INACTIVE,
            'incomplete_expired': User.SubscriptionStatus.INACTIVE,
            'trialing': User.SubscriptionStatus.ACTIVE,
        }
        
        new_status = status_mapping.get(
            subscription['status'],
            User.SubscriptionStatus.INACTIVE
        )
        
        with transaction.atomic():
            user.subscription_status = new_status
            user.current_plan = plan
            user.save(update_fields=[
                'subscription_status',
                'current_plan',
                'updated_at',
            ])
        
        logger.info(f"Subscription updated for user {user.id}: status={new_status}, plan={plan}")
    
    @staticmethod
    def handle_customer_subscription_deleted(event: Dict[str, Any]) -> None:
        subscription = event['data']['object']
        customer_id = subscription.get('customer')
        
        if not customer_id:
            return
        
        try:
            user = User.objects.get(stripe_customer_id=customer_id)
        except User.DoesNotExist:
            logger.error(f"No user found for customer {customer_id}")
            return
        
        with transaction.atomic():
            user.subscription_status = User.SubscriptionStatus.CANCELED
            user.current_plan = User.Plan.NONE
            user.stripe_subscription_id = None
            user.save(update_fields=[
                'subscription_status',
                'current_plan',
                'stripe_subscription_id',
                'updated_at',
            ])
        
        logger.info(f"Subscription deleted for user {user.id}")
    
    @staticmethod
    def handle_invoice_paid(event: Dict[str, Any]) -> None:
        invoice = event['data']['object']
        customer_id = invoice.get('customer')
        amount_paid = invoice.get('amount_paid', 0)
        
        if not customer_id:
            return
        
        if amount_paid <= 0:
            logger.info(f"Skipping invoice with amount_paid={amount_paid}")
            return
        
        try:
            user = User.objects.get(stripe_customer_id=customer_id)
        except User.DoesNotExist:
            logger.error(f"No user found for customer {customer_id}")
            return
        
        with transaction.atomic():
            from django.db.models import F
            User.objects.filter(id=user.id).update(
                total_amount_paid=F('total_amount_paid') + amount_paid
            )
        
        logger.info(f"Invoice paid for user {user.id}: amount={amount_paid} cents")
    
    @staticmethod
    def handle_invoice_payment_failed(event: Dict[str, Any]) -> None:
        invoice = event['data']['object']
        customer_id = invoice.get('customer')
        
        if not customer_id:
            return
        
        try:
            user = User.objects.get(stripe_customer_id=customer_id)
        except User.DoesNotExist:
            logger.error(f"No user found for customer {customer_id}")
            return
        
        with transaction.atomic():
            user.subscription_status = User.SubscriptionStatus.PAST_DUE
            user.save(update_fields=['subscription_status', 'updated_at'])
        
        logger.warning(f"Payment failed for user {user.id}")
    
    @classmethod
    def get_handler(cls, event_type: str):
        handlers = {
            'checkout.session.completed': cls.handle_checkout_session_completed,
            'customer.subscription.created': cls.handle_customer_subscription_created,
            'customer.subscription.updated': cls.handle_customer_subscription_updated,
            'customer.subscription.deleted': cls.handle_customer_subscription_deleted,
            'invoice.paid': cls.handle_invoice_paid,
            'invoice.payment_failed': cls.handle_invoice_payment_failed,
        }
        return handlers.get(event_type)
