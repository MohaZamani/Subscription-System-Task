import stripe
from django.conf import settings
from typing import Optional, Dict, Any
import logging

from apps.users.models import User
from .constants import get_stripe_price_id, get_plan_from_price_id

logger = logging.getLogger(__name__)

stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeService:
    @staticmethod
    def create_customer(user: User) -> str:
        if user.stripe_customer_id:
            return user.stripe_customer_id
        
        customer = stripe.Customer.create(
            email=user.email,
            name=user.get_full_name() or user.username,
            metadata={
                'user_id': str(user.id),
                'username': user.username,
            }
        )
        
        user.stripe_customer_id = customer.id
        user.save(update_fields=['stripe_customer_id', 'updated_at'])
        
        logger.info(f"Created Stripe customer {customer.id} for user {user.id}")
        return customer.id
    
    @staticmethod
    def create_checkout_session(
        user: User,
        plan: str,
        success_url: str,
        cancel_url: str,
    ) -> Dict[str, Any]:
        customer_id = StripeService.create_customer(user)
        
        price_id = get_stripe_price_id(plan)
        if not price_id:
            raise ValueError(f"Invalid plan: {plan}")
        
        session = stripe.checkout.Session.create(
            customer=customer_id,
            payment_method_types=['card'],
            line_items=[{
                'price': price_id,
                'quantity': 1,
            }],
            mode='subscription',
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={
                'user_id': str(user.id),
                'plan': plan,
            },
        )
        
        logger.info(f"Created checkout session {session.id} for user {user.id}, plan {plan}")
        
        return {
            'session_id': session.id,
            'checkout_url': session.url,
        }
    
    @staticmethod
    def create_billing_portal_session(
        user: User,
        return_url: str,
    ) -> Dict[str, Any]:
        if not user.stripe_customer_id:
            raise ValueError("User does not have a Stripe customer ID")
        
        session = stripe.billing_portal.Session.create(
            customer=user.stripe_customer_id,
            return_url=return_url,
        )
        
        logger.info(f"Created billing portal session for user {user.id}")
        
        return {
            'portal_url': session.url,
        }
    
    @staticmethod
    def change_subscription(
        user: User,
        new_plan: str,
    ) -> Dict[str, Any]:
        if not user.stripe_subscription_id:
            raise ValueError("User does not have an active subscription")
        
        new_price_id = get_stripe_price_id(new_plan)
        if not new_price_id:
            raise ValueError(f"Invalid plan: {new_plan}")
        
        subscription = stripe.Subscription.retrieve(user.stripe_subscription_id)
        
        updated_subscription = stripe.Subscription.modify(
            user.stripe_subscription_id,
            items=[{
                'id': subscription['items']['data'][0].id,
                'price': new_price_id,
            }],
            proration_behavior='create_prorations',
            metadata={
                'plan': new_plan,
            },
        )
        
        user.current_plan = new_plan
        user.save(update_fields=['current_plan', 'updated_at'])
        
        logger.info(f"Changed subscription for user {user.id} to {new_plan}")
        
        return {
            'subscription_id': updated_subscription.id,
            'new_plan': new_plan,
            'status': updated_subscription.status,
        }
    
    @staticmethod
    def cancel_subscription(user: User, at_period_end: bool = True) -> Dict[str, Any]:
        if not user.stripe_subscription_id:
            raise ValueError("User does not have an active subscription")
        
        if at_period_end:
            subscription = stripe.Subscription.modify(
                user.stripe_subscription_id,
                cancel_at_period_end=True,
            )
        else:
            subscription = stripe.Subscription.delete(user.stripe_subscription_id)
            user.subscription_status = User.SubscriptionStatus.CANCELED
            user.current_plan = User.Plan.NONE
            user.stripe_subscription_id = None
            user.save(update_fields=[
                'subscription_status',
                'current_plan',
                'stripe_subscription_id',
                'updated_at',
            ])
        
        logger.info(f"Canceled subscription for user {user.id}, at_period_end={at_period_end}")
        
        return {
            'status': subscription.status if hasattr(subscription, 'status') else 'canceled',
            'cancel_at_period_end': at_period_end,
        }
    
    @staticmethod
    def get_subscription_details(user: User) -> Optional[Dict[str, Any]]:
        if not user.stripe_subscription_id:
            return None
        
        try:
            subscription = stripe.Subscription.retrieve(user.stripe_subscription_id)
            
            return {
                'id': subscription.id,
                'status': subscription.status,
                'current_period_start': subscription.current_period_start,
                'current_period_end': subscription.current_period_end,
                'cancel_at_period_end': subscription.cancel_at_period_end,
                'plan': get_plan_from_price_id(
                    subscription['items']['data'][0].price.id
                ) if subscription['items']['data'] else 'none',
            }
        except stripe.error.StripeError as e:
            logger.error(f"Error retrieving subscription for user {user.id}: {e}")
            return None
    
    @staticmethod
    def verify_webhook_signature(payload: bytes, sig_header: str) -> Dict[str, Any]:
        try:
            event = stripe.Webhook.construct_event(
                payload,
                sig_header,
                settings.STRIPE_WEBHOOK_SECRET,
            )
            return event
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Webhook signature verification failed: {e}")
            raise ValueError("Invalid signature")
