from customers.models.customer import Customer


class CustomerRepository:

    @staticmethod
    def create(**kwargs):
        """Create and save a new Customer in the database."""
        return Customer.objects.create(**kwargs)

    @staticmethod
    def get_all():
        """Return all customers (as a QuerySet)."""
        return Customer.objects.all()

    @staticmethod
    def get_by_email(email):
        """Get a customer by email. Returns None if not found (safe)."""
        return Customer.objects.filter(email=email).first()  
        # Use of .filter().first(), instead of .get(), which raises Customer.DoesNotExist if not found

    @staticmethod
    def get_by_id(customer_id):
        """Get a customer by ID. Returns None if not found (safe)."""
        return Customer.objects.filter(id=customer_id).first()

