"""Payment endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.use_cases.payment_use_cases import (
    CreatePaymentIntentUseCase,
    ConfirmPaymentUseCase
)
from src.infrastructure.database.repositories import TierListRepository
from src.infrastructure.external.stripe_service import StripePaymentService
from src.presentation.dependencies import get_db_session, get_current_user
from src.presentation.config import get_settings
from src.domain.exceptions import EntityNotFoundException
from src.domain.entities import User


router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/create-intent")
async def create_payment_intent(
    tier_list_id: int,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Create a Stripe payment intent for tier list access
    
    Returns:
    - client_secret: To be used on the frontend with Stripe.js
    """
    settings = get_settings()
    tier_list_repository = TierListRepository(session)
    payment_service = StripePaymentService(secret_key=settings.stripe_secret_key)
    
    use_case = CreatePaymentIntentUseCase(
        tier_list_repository=tier_list_repository,
        payment_service=payment_service
    )
    
    try:
        payment_intent = await use_case.execute(current_user.id, tier_list_id)
        return {
            "client_secret": payment_intent["client_secret"],
            "payment_intent_id": payment_intent["id"]
        }
    except EntityNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/confirm")
async def confirm_payment(
    payment_intent_id: str,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Confirm payment and unlock tier list editing
    """
    settings = get_settings()
    tier_list_repository = TierListRepository(session)
    payment_service = StripePaymentService(secret_key=settings.stripe_secret_key)
    
    use_case = ConfirmPaymentUseCase(
        tier_list_repository=tier_list_repository,
        payment_service=payment_service
    )
    
    try:
        success = await use_case.execute(current_user.id, payment_intent_id)
        if success:
            return {"message": "Payment confirmed successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Payment not completed"
            )
    except EntityNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        # Log the actual error for debugging
        print(f"Payment confirmation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Payment error: {str(e)}"
        )


@router.get("/config")
async def get_stripe_config():
    """
    Get Stripe publishable key for frontend
    """
    settings = get_settings()
    return {
        "publishable_key": settings.stripe_publishable_key
    }
