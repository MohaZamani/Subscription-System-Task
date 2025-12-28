from django.conf import settings


PLAN_PRICES = {
    'basic': 1000,
    'pro': 2000,
}

PLAN_NAMES = {
    'none': 'No Plan',
    'basic': 'Basic Plan',
    'pro': 'Pro Plan',
}


def get_stripe_price_id(plan: str) -> str:
    price_ids = {
        'basic': settings.STRIPE_BASIC_PRICE_ID,
        'pro': settings.STRIPE_PRO_PRICE_ID,
    }
    return price_ids.get(plan, '')


def get_plan_from_price_id(price_id: str) -> str:
    if price_id == settings.STRIPE_BASIC_PRICE_ID:
        return 'basic'
    elif price_id == settings.STRIPE_PRO_PRICE_ID:
        return 'pro'
    return 'none'
