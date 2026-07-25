from django.db import models
from common.models.base_model import BaseModel

class Customer(BaseModel):
    name = models.CharField(max_length=255)
    email = models.EmailField(
        unique=True,
        db_index=True
    )
    
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "customers"
        ordering = ["name"]

    def __str__(self):
        """Return string representation of the customer."""
        return f"{self.name} ({self.email})"