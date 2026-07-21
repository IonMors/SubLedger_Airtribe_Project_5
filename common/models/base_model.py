from django.db import models

# Create your base models here.
class BaseModel(models.Model):
    """
    Abstract base model that provides common timestamp field.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    # It stores configurations about the model
    class Meta:
        abstract = True # Don't create a db table for this class. Only let other modesl inherit from it.