# Nexus - SaaS Billing Portal Frontend

A modern Next.js 15 frontend for a SaaS billing system with Stripe integration.

## Features

- **Authentication**: JWT-based auth with login/register
- **Dashboard**: View current plan, lifetime spend, manage subscription
- **Premium Content**: Protected route for active subscribers only
- **Subscription Management**: Upgrade, downgrade, and cancel plans
- **Stripe Integration**: Checkout sessions and billing portal

## Tech Stack

- Next.js 15 (App Router)
- TypeScript
- CSS Modules
- JWT Authentication

## Getting Started

### Prerequisites

- Node.js 18+
- Backend API running on `http://localhost:8000`

### Installation

```bash
npm install
```

### Environment Variables

Create `.env.local`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### Development

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

### Production Build

```bash
npm run build
npm start
```

## Project Structure

```
src/
├── app/
│   ├── (auth)/           # Auth pages (login, register)
│   ├── (protected)/      # Protected routes (dashboard, premium)
│   ├── globals.css       # Global styles
│   ├── layout.tsx        # Root layout
│   └── page.tsx          # Landing page
├── components/
│   └── shared/           # Shared components (Header)
├── context/
│   └── AuthContext.tsx   # Authentication context
├── hooks/
│   └── useSubscription.ts # Subscription hooks
├── lib/
│   ├── api.ts            # API service layer
│   └── tokens.ts         # Token management
└── middleware.ts         # Route protection
```

## Routes

| Route | Description | Access |
|-------|-------------|--------|
| `/` | Landing page | Public |
| `/login` | Sign in | Public |
| `/register` | Sign up | Public |
| `/dashboard` | Subscription management | Authenticated |
| `/premium` | Premium content | Active subscription |

## API Integration

The frontend integrates with these backend endpoints:

- `POST /auth/register/` - Register new user
- `POST /auth/token/` - Obtain JWT token
- `POST /auth/token/refresh/` - Refresh JWT token
- `GET /user/status/` - Get user subscription status
- `POST /subscriptions/checkout/` - Create Stripe checkout
- `POST /subscriptions/change-plan/` - Change subscription plan
- `POST /subscriptions/cancel/` - Cancel subscription
- `POST /subscriptions/billing-portal/` - Open Stripe billing portal
