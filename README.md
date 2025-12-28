# 🚀 SaaS Billing Portal

A full-stack subscription management system built with **Django REST Framework** and **Next.js 15**, featuring Stripe integration for payment processing.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.0-092E20?logo=django&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-000000?logo=next.js&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0-3178C6?logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Stripe](https://img.shields.io/badge/Stripe-API-635BFF?logo=stripe&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

---

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Quick Start](#-quick-start)
- [Stripe Setup](#-stripe-setup)
- [Environment Variables](#-environment-variables)
- [API Reference](#-api-reference)
- [Project Structure](#-project-structure)
- [Development](#-development)
- [Testing](#-testing)
- [Deployment](#-deployment)

---

## ✨ Features

### Backend
- **Custom User Model** with subscription tracking
- **Lifetime Value Tracking** - stored in cents (integers) for precision
- **Stripe Webhooks** - real-time subscription and payment sync
- **JWT Authentication** - secure stateless authentication
- **Plan Management** - upgrade/downgrade subscription logic

### Frontend
- **Next.js 15 App Router** - modern React architecture
- **Server-Side Protection** - middleware-based route protection
- **Real-time Updates** - UI reflects subscription changes immediately
- **Responsive Dashboard** - manage subscriptions with ease

---

## 🏗 Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│                 │     │                  │     │                 │
│   Next.js 15    │────▶│   Django REST    │────▶│   PostgreSQL    │
│   Frontend      │     │   Framework      │     │   Database      │
│   (Port 3000)   │     │   (Port 8000)    │     │   (Port 5432)   │
│                 │     │                  │     │                 │
└─────────────────┘     └────────┬─────────┘     └─────────────────┘
                                 │
                                 │ Webhooks
                                 ▼
                        ┌─────────────────┐
                        │                 │
                        │   Stripe API    │
                        │                 │
                        └─────────────────┘
```

---

## 🛠 Tech Stack

| Layer      | Technology                                    |
|------------|-----------------------------------------------|
| Frontend   | Next.js 15, TypeScript, CSS Modules           |
| Backend    | Django 5.0, Django REST Framework             |
| Database   | PostgreSQL 16                                 |
| Auth       | JWT (Simple JWT)                              |
| Payments   | Stripe API                                    |
| Server     | Gunicorn (production), Django Dev Server      |
| Container  | Docker & Docker Compose                       |

---

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Stripe Account (Test Mode)
- Git

### Option 1: Docker (Recommended)

```bash
# 1. Clone the repository
git clone <repository-url>
cd SaaS

# 2. Copy environment file and configure
cp .env.example .env

# 3. Edit .env with your Stripe keys (see Stripe Setup section)
nano .env  # or use your preferred editor

# 4. Start all services
docker-compose up --build

# 5. Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000/api/v1/
```

### Option 2: Development Mode

```bash
# Start with hot-reloading for development
docker-compose -f docker-compose.dev.yml up --build
```

### Option 3: Local Development (No Docker)

**Terminal 1 - Backend:**
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements/development.txt

# Set environment variables
export DJANGO_SETTINGS_MODULE=config.settings.development
export STRIPE_SECRET_KEY=sk_test_xxx
export STRIPE_WEBHOOK_SECRET=whsec_xxx
export STRIPE_BASIC_PRICE_ID=price_xxx
export STRIPE_PRO_PRICE_ID=price_xxx

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver
```

**Terminal 2 - Frontend:**
```bash
cd front-end

# Install dependencies
npm install

# Create .env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1" > .env.local

# Start development server
npm run dev
```

---

## 💳 Stripe Setup

### 1. Create Stripe Account

1. Sign up at [Stripe Dashboard](https://dashboard.stripe.com)
2. Enable **Test Mode** (toggle in the dashboard)

### 2. Create Products

Go to **Products** → **Add product**:

| Product    | Price  | Billing  |
|------------|--------|----------|
| Basic Plan | $10.00 | Monthly  |
| Pro Plan   | $20.00 | Monthly  |

### 3. Get API Keys

Navigate to **Developers** → **API keys**:
- Copy **Publishable key** → `STRIPE_PUBLISHABLE_KEY`
- Copy **Secret key** → `STRIPE_SECRET_KEY`

### 4. Get Price IDs

Navigate to **Products** → Click on each product → Copy the **Price ID**:
- Basic Plan Price ID → `STRIPE_BASIC_PRICE_ID`
- Pro Plan Price ID → `STRIPE_PRO_PRICE_ID`

### 5. Configure Webhooks

Navigate to **Developers** → **Webhooks** → **Add endpoint**:

- **Endpoint URL:** `https://your-domain.com/api/v1/subscriptions/webhook/`
- **Events to listen:**
  - `checkout.session.completed`
  - `customer.subscription.created`
  - `customer.subscription.updated`
  - `customer.subscription.deleted`
  - `invoice.paid`
  - `invoice.payment_failed`

Copy the **Signing secret** → `STRIPE_WEBHOOK_SECRET`

### 6. Local Webhook Testing

```bash
# Install Stripe CLI
brew install stripe/stripe-cli/stripe  # macOS
# or download from https://stripe.com/docs/stripe-cli

# Login to Stripe
stripe login

# Forward webhooks to local server
stripe listen --forward-to localhost:8000/api/v1/subscriptions/webhook/
```

---

## 🔐 Environment Variables

Create a `.env` file in the project root:

```env
# ===========================================
# Database Configuration
# ===========================================
DB_NAME=saas_db
DB_USER=postgres
DB_PASSWORD=your_secure_password

# ===========================================
# Django Configuration
# ===========================================
DJANGO_SECRET_KEY=your-super-secret-django-key-change-in-production
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# ===========================================
# Stripe Configuration (Required)
# ===========================================
STRIPE_SECRET_KEY=sk_test_xxxxxxxxxxxxxxxxxxxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxxxxxxxxxxxxxxxxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxxxxxxxxxxxxxxxxx
STRIPE_BASIC_PRICE_ID=price_xxxxxxxxxxxxxxxxxxxx
STRIPE_PRO_PRICE_ID=price_xxxxxxxxxxxxxxxxxxxx

# ===========================================
# Frontend Configuration
# ===========================================
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1

# ===========================================
# CORS Configuration
# ===========================================
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

---

## 📖 API Reference

### Authentication

| Endpoint                      | Method | Description           |
|-------------------------------|--------|-----------------------|
| `/api/v1/auth/register/`      | POST   | Register new user     |
| `/api/v1/auth/token/`         | POST   | Obtain JWT token      |
| `/api/v1/auth/token/refresh/` | POST   | Refresh JWT token     |
| `/api/v1/auth/token/verify/`  | POST   | Verify JWT token      |

### User

| Endpoint               | Method | Description                  |
|------------------------|--------|------------------------------|
| `/api/v1/user/status/` | GET    | Get user subscription status |
| `/api/v1/user/stats/`  | GET    | Get detailed user statistics |

### Subscriptions

| Endpoint                            | Method | Description                   |
|-------------------------------------|--------|-------------------------------|
| `/api/v1/subscriptions/checkout/`   | POST   | Create Stripe checkout session|
| `/api/v1/subscriptions/change-plan/`| POST   | Upgrade/downgrade plan        |
| `/api/v1/subscriptions/cancel/`     | POST   | Cancel subscription           |
| `/api/v1/subscriptions/details/`    | GET    | Get subscription details      |
| `/api/v1/subscriptions/billing-portal/` | POST | Create billing portal session|
| `/api/v1/subscriptions/webhook/`    | POST   | Stripe webhook endpoint       |

### Example: Create Checkout Session

```bash
curl -X POST http://localhost:8000/api/v1/subscriptions/checkout/ \
  -H "Authorization: Bearer <your-jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "plan": "basic",
    "success_url": "http://localhost:3000/dashboard?success=true",
    "cancel_url": "http://localhost:3000/dashboard?canceled=true"
  }'
```

### Example: Upgrade/Downgrade Plan

```bash
curl -X POST http://localhost:8000/api/v1/subscriptions/change-plan/ \
  -H "Authorization: Bearer <your-jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{"new_plan": "pro"}'
```

---

## 📂 Project Structure

```
SaaS/
├── docker-compose.yml          # Production Docker orchestration
├── docker-compose.dev.yml      # Development Docker orchestration
├── .env.example                # Environment variables template
├── README.md                   # This file
│
├── backend/                    # Django REST API
│   ├── apps/
│   │   ├── api/               # API endpoints
│   │   ├── users/             # Custom user model
│   │   └── subscriptions/     # Stripe integration
│   ├── config/
│   │   ├── settings/          # Environment-specific settings
│   │   ├── urls.py            # URL configuration
│   │   └── wsgi.py            # WSGI entry point
│   ├── Dockerfile             # Production Dockerfile
│   ├── Dockerfile.dev         # Development Dockerfile
│   └── requirements/          # Python dependencies
│
└── front-end/                  # Next.js Frontend
    ├── src/
    │   ├── app/               # App Router pages
    │   │   ├── (auth)/        # Auth pages (login, register)
    │   │   └── (protected)/   # Protected routes (dashboard, premium)
    │   ├── components/        # Reusable components
    │   ├── context/           # React context (AuthContext)
    │   ├── hooks/             # Custom hooks
    │   ├── lib/               # API service & utilities
    │   └── middleware.ts      # Route protection
    ├── Dockerfile             # Production Dockerfile
    └── Dockerfile.dev         # Development Dockerfile
```

---

## 💻 Development

### Frontend Routes

| Route        | Description             | Access              |
|--------------|-------------------------|---------------------|
| `/`          | Landing page            | Public              |
| `/login`     | Sign in                 | Public              |
| `/register`  | Sign up                 | Public              |
| `/dashboard` | Subscription management | Authenticated       |
| `/premium`   | Premium content         | Active subscription |

### User Model Fields

| Field                   | Type           | Description                              |
|-------------------------|----------------|------------------------------------------|
| `subscription_status`   | CharField      | `active`, `inactive`, `canceled`, `past_due` |
| `current_plan`          | CharField      | `none`, `basic`, `pro`                   |
| `total_amount_paid`     | BigIntegerField| Lifetime value in **cents**              |
| `stripe_customer_id`    | CharField      | Stripe customer ID                       |
| `stripe_subscription_id`| CharField      | Stripe subscription ID                   |

### Webhook Events Handled

| Event                          | Action                                |
|--------------------------------|---------------------------------------|
| `checkout.session.completed`   | Sets subscription as active           |
| `customer.subscription.created`| Links subscription to user            |
| `customer.subscription.updated`| Syncs plan changes                    |
| `customer.subscription.deleted`| Sets subscription as canceled         |
| `invoice.paid`                 | **Increments `total_amount_paid`**    |
| `invoice.payment_failed`       | Sets status to `past_due`             |

---

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=apps

# Run specific test file
pytest tests/test_subscriptions.py
```

### Test Cards (Stripe)

| Card Number         | Scenario            |
|---------------------|---------------------|
| 4242 4242 4242 4242 | Successful payment  |
| 4000 0000 0000 0002 | Card declined       |
| 4000 0000 0000 3220 | 3D Secure required  |

---

## 🚢 Deployment

### Production Checklist

- [ ] Set strong `DJANGO_SECRET_KEY`
- [ ] Configure `DJANGO_ALLOWED_HOSTS` for your domain
- [ ] Use production Stripe keys (not test keys)
- [ ] Set `SECURE_SSL_REDIRECT=True`
- [ ] Configure `CORS_ALLOWED_ORIGINS` for your frontend domain
- [ ] Set up proper database credentials
- [ ] Configure webhook URL with your production domain

### Docker Production Deployment

```bash
# Start production services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Remove volumes (careful - this deletes data!)
docker-compose down -v
```

### Health Check

```bash
# Check backend health
curl http://localhost:8000/api/v1/health/
```

---

## 📝 License

MIT

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

