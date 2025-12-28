import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .stripe_service import StripeService
from .webhook_handlers import WebhookHandlers
from .serializers import (
    CheckoutSessionSerializer,
    CheckoutSessionResponseSerializer,
    BillingPortalSerializer,
    BillingPortalResponseSerializer,
    ChangePlanSerializer,
    ChangePlanResponseSerializer,
    CancelSubscriptionSerializer,
    CancelSubscriptionResponseSerializer,
    SubscriptionDetailsSerializer,
)

logger = logging.getLogger(__name__)


class CreateCheckoutSessionView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = CheckoutSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            result = StripeService.create_checkout_session(
                user=request.user,
                plan=serializer.validated_data['plan'],
                success_url=serializer.validated_data['success_url'],
                cancel_url=serializer.validated_data['cancel_url'],
            )
            
            response_serializer = CheckoutSessionResponseSerializer(result)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
            
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"Error creating checkout session: {e}")
            return Response(
                {'error': 'Failed to create checkout session'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CreateBillingPortalView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = BillingPortalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            result = StripeService.create_billing_portal_session(
                user=request.user,
                return_url=serializer.validated_data['return_url'],
            )
            
            response_serializer = BillingPortalResponseSerializer(result)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
            
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"Error creating billing portal: {e}")
            return Response(
                {'error': 'Failed to create billing portal session'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ChangePlanView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePlanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            result = StripeService.change_subscription(
                user=request.user,
                new_plan=serializer.validated_data['new_plan'],
            )
            
            response_serializer = ChangePlanResponseSerializer(result)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
            
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"Error changing plan: {e}")
            return Response(
                {'error': 'Failed to change subscription plan'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CancelSubscriptionView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = CancelSubscriptionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            result = StripeService.cancel_subscription(
                user=request.user,
                at_period_end=serializer.validated_data['at_period_end'],
            )
            
            response_serializer = CancelSubscriptionResponseSerializer(result)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
            
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"Error canceling subscription: {e}")
            return Response(
                {'error': 'Failed to cancel subscription'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SubscriptionDetailsView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        details = StripeService.get_subscription_details(request.user)
        
        if not details:
            return Response(
                {'message': 'No active subscription'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = SubscriptionDetailsSerializer(details)
        return Response(serializer.data, status=status.HTTP_200_OK)


@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')
        
        if not sig_header:
            logger.warning("Missing Stripe signature header")
            return Response(
                {'error': 'Missing signature'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            event = StripeService.verify_webhook_signature(payload, sig_header)
        except ValueError as e:
            logger.error(f"Invalid webhook signature: {e}")
            return Response(
                {'error': 'Invalid signature'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        event_type = event.get('type', '')
        logger.info(f"Received Stripe webhook: {event_type}")
        
        handler = WebhookHandlers.get_handler(event_type)
        
        if handler:
            try:
                handler(event)
                logger.info(f"Successfully processed {event_type}")
            except Exception as e:
                logger.error(f"Error processing {event_type}: {e}")
        else:
            logger.debug(f"No handler for event type: {event_type}")
        
        return Response({'status': 'received'}, status=status.HTTP_200_OK)
