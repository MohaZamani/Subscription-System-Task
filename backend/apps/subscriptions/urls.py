from django.urls import path
from . import views

app_name = 'subscriptions'

urlpatterns = [
    path('checkout/', views.CreateCheckoutSessionView.as_view(), name='checkout'),
    path('billing-portal/', views.CreateBillingPortalView.as_view(), name='billing-portal'),
    path('change-plan/', views.ChangePlanView.as_view(), name='change-plan'),
    path('cancel/', views.CancelSubscriptionView.as_view(), name='cancel'),
    path('details/', views.SubscriptionDetailsView.as_view(), name='details'),
    path('webhook/', views.StripeWebhookView.as_view(), name='webhook'),
]
