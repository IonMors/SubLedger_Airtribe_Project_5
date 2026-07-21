"""
Customers models package.
This ensures that Django imports the model when it loads customers.models
"""
from .customers import Customer

__all__ = [
    Customer,
]
