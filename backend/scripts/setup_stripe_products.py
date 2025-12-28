#!/usr/bin/env python
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import stripe

stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')

if not stripe.api_key:
    print("Error: STRIPE_SECRET_KEY environment variable not set")
    sys.exit(1)


def create_products_and_prices():
    print("Creating Stripe products and prices...")
    print("-" * 50)
    
    basic_product = stripe.Product.create(
        name="Basic Plan",
        description="Basic subscription plan with essential features",
        metadata={'plan_type': 'basic'}
    )
    print(f"Created Basic Plan product: {basic_product.id}")
    
    basic_price = stripe.Price.create(
        product=basic_product.id,
        unit_amount=1000,
        currency="usd",
        recurring={"interval": "month", "interval_count": 1},
        metadata={'plan_type': 'basic'}
    )
    print(f"Created Basic Plan price: {basic_price.id} ($10.00/month)")
    
    pro_product = stripe.Product.create(
        name="Pro Plan",
        description="Pro subscription plan with all features",
        metadata={'plan_type': 'pro'}
    )
    print(f"Created Pro Plan product: {pro_product.id}")
    
    pro_price = stripe.Price.create(
        product=pro_product.id,
        unit_amount=2000,
        currency="usd",
        recurring={"interval": "month", "interval_count": 1},
        metadata={'plan_type': 'pro'}
    )
    print(f"Created Pro Plan price: {pro_price.id} ($20.00/month)")
    
    print("-" * 50)
    print("\nAdd these to your .env file:")
    print(f"STRIPE_BASIC_PRICE_ID={basic_price.id}")
    print(f"STRIPE_PRO_PRICE_ID={pro_price.id}")
    
    return {
        'basic': {'product_id': basic_product.id, 'price_id': basic_price.id},
        'pro': {'product_id': pro_product.id, 'price_id': pro_price.id}
    }


if __name__ == '__main__':
    try:
        create_products_and_prices()
        print("\nSetup complete!")
    except stripe.error.StripeError as e:
        print(f"Stripe error: {e}")
        sys.exit(1)
