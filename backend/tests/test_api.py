import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpassword123'
    )


@pytest.fixture
def authenticated_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.mark.django_db
class TestHealthCheck:
    def test_health_check(self, api_client):
        response = api_client.get('/api/v1/health/')
        
        assert response.status_code == 200
        assert response.data['status'] == 'healthy'


@pytest.mark.django_db
class TestRegistration:
    def test_register_user(self, api_client):
        response = api_client.post('/api/v1/auth/register/', {
            'email': 'newuser@example.com',
            'password': 'securepassword123'
        })
        
        assert response.status_code == 201
        assert response.data['email'] == 'newuser@example.com'
        assert User.objects.filter(email='newuser@example.com').exists()
    
    def test_register_duplicate_email(self, api_client, user):
        response = api_client.post('/api/v1/auth/register/', {
            'email': user.email,
            'password': 'securepassword123'
        })
        
        assert response.status_code == 400


@pytest.mark.django_db
class TestUserStatus:
    def test_get_user_status_unauthenticated(self, api_client):
        response = api_client.get('/api/v1/user/status/')
        
        assert response.status_code == 401
    
    def test_get_user_status(self, authenticated_client, user):
        response = authenticated_client.get('/api/v1/user/status/')
        
        assert response.status_code == 200
        assert response.data['email'] == user.email
        assert response.data['subscription_status'] == 'inactive'
        assert response.data['current_plan'] == 'none'
        assert response.data['total_amount_paid'] == 0


@pytest.mark.django_db
class TestUserStats:
    def test_get_user_stats(self, authenticated_client, user):
        user.subscription_status = 'active'
        user.current_plan = 'basic'
        user.total_amount_paid = 3000
        user.save()
        
        response = authenticated_client.get('/api/v1/user/stats/')
        
        assert response.status_code == 200
        assert response.data['current_plan'] == 'basic'
        assert response.data['subscription_status'] == 'active'
        assert response.data['total_amount_paid_cents'] == 3000
        assert response.data['total_amount_paid_formatted'] == '$30.00'
        assert response.data['has_active_subscription'] is True
