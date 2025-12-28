from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator


class User(AbstractUser):
    class SubscriptionStatus(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'
        CANCELED = 'canceled', 'Canceled'
        PAST_DUE = 'past_due', 'Past Due'
    
    class Plan(models.TextChoices):
        NONE = 'none', 'No Plan'
        BASIC = 'basic', 'Basic Plan'
        PRO = 'pro', 'Pro Plan'
    
    # Use email as the unique identifier for authentication
    email = models.EmailField(unique=True)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    subscription_status = models.CharField(
        max_length=20,
        choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.INACTIVE,
        db_index=True,
    )
    
    current_plan = models.CharField(
        max_length=20,
        choices=Plan.choices,
        default=Plan.NONE,
        db_index=True,
    )
    
    total_amount_paid = models.BigIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
    )
    
    stripe_customer_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        unique=True,
        db_index=True,
    )
    
    stripe_subscription_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        unique=True,
        db_index=True,
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.email or self.username
    
    @property
    def total_amount_paid_dollars(self) -> float:
        return self.total_amount_paid / 100
    
    @property
    def total_amount_paid_formatted(self) -> str:
        return f"${self.total_amount_paid / 100:.2f}"
    
    @property
    def has_active_subscription(self) -> bool:
        return self.subscription_status == self.SubscriptionStatus.ACTIVE
    
    def add_payment(self, amount_cents: int) -> None:
        if amount_cents < 0:
            raise ValueError("Payment amount cannot be negative")
        self.total_amount_paid += amount_cents
        self.save(update_fields=['total_amount_paid', 'updated_at'])
