import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    def test_create_user(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.subscription_status == 'inactive'
        assert user.current_plan == 'none'
        assert user.total_amount_paid == 0
    
    def test_total_amount_paid_formatted(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        
        assert user.total_amount_paid_formatted == '$0.00'
        
        user.total_amount_paid = 1000
        assert user.total_amount_paid_formatted == '$10.00'
        
        user.total_amount_paid = 2550
        assert user.total_amount_paid_formatted == '$25.50'
    
    def test_has_active_subscription(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        
        assert user.has_active_subscription is False
        
        user.subscription_status = 'active'
        assert user.has_active_subscription is True
        
        user.subscription_status = 'canceled'
        assert user.has_active_subscription is False
    
    def test_add_payment(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        
        user.add_payment(1000)
        user.refresh_from_db()
        assert user.total_amount_paid == 1000
        
        user.add_payment(2000)
        user.refresh_from_db()
        assert user.total_amount_paid == 3000
    
    def test_add_payment_negative_raises_error(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        
        with pytest.raises(ValueError):
            user.add_payment(-100)
