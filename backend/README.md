# SaaS Billing Portal - Backend

A robust Django REST API backend for a SaaS billing portal with Stripe integration.

## Features

- **User Management**: Custom user model with subscription tracking
- **Subscription Management**: Upgrade/downgrade plans via Stripe
- **Lifetime Value Tracking**: Track total amount paid per user (stored in cents)
- **Stripe Webhooks**: Real-time subscription and payment sync
- **JWT Authentication**: Secure API authentication
- **Docker Support**: Production-ready containerization

## Tech Stack

- **Framework**: Django 5.0+
- **API**: Django REST Framework
- **Database**: PostgreSQL
- **Authentication**: JWT (Simple JWT)
- **Payments**: Stripe
- **Server**: Gunicorn
- **Containerization**: Docker & Docker Compose

## Project Structure

```
backend/
├── config/                     # Project configuration
│   ├── settings/
│   │   ├── base.py            # Common settings
│   │   ├── development.py     # Development settings
│   │   └── production.py      # Production settings
│   ├── urls.py                # Root URL configuration
│   └── wsgi.py                # WSGI entry point
├── apps/
│   ├── api/                   # API endpoints
│   ├── users/                 # Custom user model
│   ├── subscriptions/         # Stripe integration
│   └── core/                  # Shared functionality
├── Dockerfile                 # Production Dockerfile
├── Dockerfile.dev             # Development Dockerfile
├── docker-compose.yml         # Production compose
├── docker-compose.dev.yml     # Development compose
└── requirements/              # Dependencies
```

## Quick Start

### Prerequisites

- Python 3.12+
- PostgreSQL 16+
- Docker & Docker Compose (optional)
- Stripe Account (Test Mode)

### Stripe Setup

1. Create a [Stripe Account](https://stripe.com)
2. Go to **Products** and create two products:
   - **Basic Plan**: $10/month (recurring)
   - **Pro Plan**: $20/month (recurring)
3. Copy the Price IDs for both products
4. Go to **Developers > Webhooks** and create an endpoint:
   - URL: `https://your-domain.com/api/v1/subscriptions/webhook/`
   - Events to listen: 
     - `checkout.session.completed`
     - `customer.subscription.created`
     - `customer.subscription.updated`
     - `customer.subscription.deleted`
     - `invoice.paid`
     - `invoice.payment_failed`

### Option 1: Docker (Recommended)

```bash
# Clone and enter the directory
cd backend

# Copy environment file
cp .env.example .env
# Edit .env with your Stripe keys

# Start services (development)
docker-compose -f docker-compose.dev.yml up --build

# Or for production
docker-compose up --build
```

### Option 2: Local Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements/development.txt

# Copy and configure environment
cp .env.example .env
# Edit .env with your database and Stripe settings

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

## API Endpoints

### Authentication

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/auth/register/` | POST | Register new user |
| `/api/v1/auth/token/` | POST | Obtain JWT token |
| `/api/v1/auth/token/refresh/` | POST | Refresh JWT token |
| `/api/v1/auth/token/verify/` | POST | Verify JWT token |

### User

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/user/status/` | GET | Get user subscription status |
| `/api/v1/user/stats/` | GET | Get detailed user statistics |

### Subscriptions

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/subscriptions/checkout/` | POST | Create Stripe checkout session |
| `/api/v1/subscriptions/change-plan/` | POST | Upgrade/downgrade subscription |
| `/api/v1/subscriptions/cancel/` | POST | Cancel subscription |
| `/api/v1/subscriptions/details/` | GET | Get subscription details |
| `/api/v1/subscriptions/billing-portal/` | POST | Create billing portal session |
| `/api/v1/subscriptions/webhook/` | POST | Stripe webhook endpoint |

### Health Check

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/health/` | GET | Service health check |

## API Usage Examples

### Register User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "securepassword123"}'
```

### Get JWT Token

```bash
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "securepassword123"}'
```

### Get User Status

```bash
curl -X GET http://localhost:8000/api/v1/user/status/ \
  -H "Authorization: Bearer <your-access-token>"
```

### Create Checkout Session

```bash
curl -X POST http://localhost:8000/api/v1/subscriptions/checkout/ \
  -H "Authorization: Bearer <your-access-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "plan": "basic",
    "success_url": "http://localhost:3000/dashboard?success=true",
    "cancel_url": "http://localhost:3000/dashboard?canceled=true"
  }'
```

### Upgrade/Downgrade Plan

```bash
curl -X POST http://localhost:8000/api/v1/subscriptions/change-plan/ \
  -H "Authorization: Bearer <your-access-token>" \
  -H "Content-Type: application/json" \
  -d '{"new_plan": "pro"}'
```

## User Model

The custom User model includes:

| Field | Type | Description |
|-------|------|-------------|
| `subscription_status` | CharField | `active`, `inactive`, `canceled`, `past_due` |
| `current_plan` | CharField | `none`, `basic`, `pro` |
| `total_amount_paid` | BigIntegerField | Lifetime value in **cents** |
| `stripe_customer_id` | CharField | Stripe customer ID |
| `stripe_subscription_id` | CharField | Stripe subscription ID |

### Why Cents?

Storing monetary values as integers (cents) prevents floating-point precision issues:
- `$10.00` → `1000` cents
- `$20.50` → `2050` cents

## Webhook Logic

The webhook handler processes Stripe events:

1. **`checkout.session.completed`**: Sets subscription as active
2. **`customer.subscription.updated`**: Syncs plan changes
3. **`customer.subscription.deleted`**: Sets subscription as canceled
4. **`invoice.paid`**: **Increments `total_amount_paid`**
5. **`invoice.payment_failed`**: Sets status to `past_due`

## Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DJANGO_SECRET_KEY` | Django secret key | `your-secret-key` |
| `DB_NAME` | PostgreSQL database name | `saas_db` |
| `DB_USER` | PostgreSQL user | `postgres` |
| `DB_PASSWORD` | PostgreSQL password | `postgres` |
| `DB_HOST` | PostgreSQL host | `localhost` |
| `STRIPE_SECRET_KEY` | Stripe secret key | `sk_test_...` |
| `STRIPE_WEBHOOK_SECRET` | Stripe webhook secret | `whsec_...` |
| `STRIPE_BASIC_PRICE_ID` | Basic plan price ID | `price_...` |
| `STRIPE_PRO_PRICE_ID` | Pro plan price ID | `price_...` |

## Testing Webhooks Locally

Use Stripe CLI to forward webhooks to your local server:

```bash
# Install Stripe CLI
brew install stripe/stripe-cli/stripe

# Login to Stripe
stripe login

# Forward webhooks to local server
stripe listen --forward-to localhost:8000/api/v1/subscriptions/webhook/
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=apps

# Run specific test file
pytest tests/test_subscriptions.py
```

## Production Deployment

1. Set `DJANGO_SETTINGS_MODULE=config.settings.production`
2. Set a strong `DJANGO_SECRET_KEY`
3. Configure proper `DJANGO_ALLOWED_HOSTS`
4. Set `CORS_ALLOWED_ORIGINS` for your frontend domain
5. Use production Stripe keys
6. Enable SSL with `SECURE_SSL_REDIRECT=True`

```bash
# Production with Docker
docker-compose up -d

# View logs
docker-compose logs -f backend
```

## License

MIT
