"""
Customers models package.
This ensures that Django imports the model when it loads customers.models
"""
from .customer import Customer

__all__ = [
    "Customer",
]
