from django.test import TestCase

from customers.models.customer import Customer


class CustomerModelTest(TestCase):

    def test_customer_email_is_unique(self):
        """Test 1 — Customer Email Must Be Unique."""

        Customer.objects.create(
            name="John",
            email="john@test.com",
        )

        with self.assertRaises(Exception):
            Customer.objects.create(
                name="John 2",
                email="john@test.com",
            )