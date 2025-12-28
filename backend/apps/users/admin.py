from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'email',
        'username',
        'current_plan',
        'subscription_status',
        'total_amount_paid_formatted',
        'is_active',
        'created_at',
    )
    
    list_filter = (
        'subscription_status',
        'current_plan',
        'is_active',
        'is_staff',
        'created_at',
    )
    
    search_fields = (
        'email',
        'username',
        'stripe_customer_id',
    )
    
    readonly_fields = (
        'stripe_customer_id',
        'stripe_subscription_id',
        'total_amount_paid',
        'created_at',
        'updated_at',
    )
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Subscription', {
            'fields': (
                'subscription_status',
                'current_plan',
                'total_amount_paid',
            ),
        }),
        ('Stripe', {
            'fields': (
                'stripe_customer_id',
                'stripe_subscription_id',
            ),
            'classes': ('collapse',),
        }),
        ('Timestamps', {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',),
        }),
    )
    
    def total_amount_paid_formatted(self, obj):
        return obj.total_amount_paid_formatted
    total_amount_paid_formatted.short_description = 'Lifetime Value'
