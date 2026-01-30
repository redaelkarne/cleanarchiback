"""Payment use cases"""
from src.domain.repositories import ITierListRepository
from src.domain.exceptions import EntityNotFoundException
from src.application.dtos import PaymentIntentDTO


class CreatePaymentIntentUseCase:
    """Use case to create Stripe payment intent"""
    
    def __init__(
        self,
        tier_list_repository: ITierListRepository,
        payment_service,  # Stripe service
    ):
        self.tier_list_repository = tier_list_repository
        self.payment_service = payment_service
    
    async def execute(
        self,
        user_id: int,
        tier_list_id: int
    ) -> dict:
        """Create payment intent for tier list"""
        # Get tier list
        tier_list = await self.tier_list_repository.get_by_id(tier_list_id)
        if not tier_list or tier_list.user_id != user_id:
            raise EntityNotFoundException("Tier list not found")
        
        # Create payment intent (e.g., 9.99 EUR)
        payment_intent = await self.payment_service.create_payment_intent(
            amount=999,  # in cents
            currency="eur",
            metadata={
                "tier_list_id": tier_list_id,
                "user_id": user_id
            }
        )
        
        return payment_intent


class ConfirmPaymentUseCase:
    """Use case to confirm payment and unlock tier list"""
    
    def __init__(
        self,
        tier_list_repository: ITierListRepository,
        payment_service,  # Stripe service
    ):
        self.tier_list_repository = tier_list_repository
        self.payment_service = payment_service
    
    async def execute(
        self,
        user_id: int,
        payment_intent_id: str
    ) -> bool:
        """Confirm payment and update tier list"""
        # MODE TEST: Accept payment without actual Stripe card confirmation
        # In production with React frontend, Stripe.js confirms the payment
        # and we just verify the status is 'succeeded'
        
        # Get payment intent to extract metadata
        try:
            payment = await self.payment_service.retrieve_payment_intent(payment_intent_id)
        except Exception as e:
            raise Exception(f"Failed to retrieve payment: {str(e)}")
        
        # Get tier list from metadata
        if 'tier_list_id' not in payment['metadata']:
            raise Exception("Payment metadata missing tier_list_id")
            
        tier_list_id = int(payment['metadata']['tier_list_id'])
        tier_list = await self.tier_list_repository.get_by_id(tier_list_id)
        
        if not tier_list or tier_list.user_id != user_id:
            raise EntityNotFoundException("Tier list not found")
        
        # MODE TEST: Accept any payment status (requires_payment_method, succeeded, etc.)
        # In production: Check that payment['status'] == 'succeeded'
        tier_list.is_paid = True
        tier_list.payment_id = payment_intent_id
        await self.tier_list_repository.update(tier_list)
        
        return True
