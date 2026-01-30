"""Stripe payment service"""
import stripe
from typing import Dict


class StripePaymentService:
    """Service for Stripe payment processing"""
    
    def __init__(self, secret_key: str):
        stripe.api_key = secret_key
    
    async def create_payment_intent(
        self,
        amount: int,
        currency: str = "eur",
        metadata: Dict = None
    ) -> Dict:
        """
        Create a payment intent
        
        Args:
            amount: Amount in cents (e.g., 999 for 9.99 EUR)
            currency: Currency code
            metadata: Additional metadata
        
        Returns:
            Payment intent object
        """
        try:
            payment_intent = stripe.PaymentIntent.create(
                amount=amount,
                currency=currency,
                metadata=metadata or {},
                automatic_payment_methods={
                    'enabled': True,
                }
            )
            return {
                'id': payment_intent.id,
                'client_secret': payment_intent.client_secret,
                'amount': payment_intent.amount,
                'currency': payment_intent.currency,
                'status': payment_intent.status,
                'metadata': payment_intent.metadata
            }
        except stripe.error.StripeError as e:
            raise Exception(f"Stripe error: {str(e)}")
    
    async def retrieve_payment_intent(self, payment_intent_id: str) -> Dict:
        """
        Retrieve a payment intent
        
        Args:
            payment_intent_id: ID of the payment intent
        
        Returns:
            Payment intent object
        """
        try:
            payment_intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            return {
                'id': payment_intent.id,
                'amount': payment_intent.amount,
                'currency': payment_intent.currency,
                'status': payment_intent.status,
                'metadata': payment_intent.metadata
            }
        except stripe.error.StripeError as e:
            raise Exception(f"Stripe error: {str(e)}")
    
    async def confirm_payment_intent(self, payment_intent_id: str) -> Dict:
        """
        Confirm a payment intent (for testing purposes)
        
        Args:
            payment_intent_id: ID of the payment intent
        
        Returns:
            Confirmed payment intent
        """
        try:
            # In test mode, confirm with test card
            payment_intent = stripe.PaymentIntent.confirm(
                payment_intent_id,
                payment_method='pm_card_visa',  # Stripe test card
            )
            return {
                'id': payment_intent.id,
                'amount': payment_intent.amount,
                'currency': payment_intent.currency,
                'status': payment_intent.status,
                'metadata': payment_intent.metadata
            }
        except stripe.error.StripeError as e:
            raise Exception(f"Stripe error: {str(e)}")
        try:
            payment_intent = stripe.PaymentIntent.confirm(payment_intent_id)
            return {
                'id': payment_intent.id,
                'status': payment_intent.status,
                'metadata': payment_intent.metadata
            }
        except stripe.error.StripeError as e:
            raise Exception(f"Stripe error: {str(e)}")
