"""Domain exceptions"""


class DomainException(Exception):
    """Base domain exception"""
    pass


class EntityNotFoundException(DomainException):
    """Entity not found"""
    pass


class DuplicateEntityException(DomainException):
    """Entity already exists"""
    pass


class BusinessRuleViolationException(DomainException):
    """Business rule violated"""
    pass


class MaxLogoLimitException(BusinessRuleViolationException):
    """Maximum logo limit reached"""
    def __init__(self):
        super().__init__("Maximum limit of 10 logos reached")


class PaymentRequiredException(BusinessRuleViolationException):
    """Payment required to proceed"""
    def __init__(self):
        super().__init__("Payment required to fill tier list")


class UnauthorizedException(DomainException):
    """Unauthorized access"""
    pass
