from django.test import TestCase

from billing.services.plan import PlanService


class PlanServiceTest(TestCase):

    def test_plan_price_must_be_positive(self):
        """Test 2 — Plan Price Must Be Greater Than Zero."""

        with self.assertRaises(ValueError):
            PlanService.create_plan({
                "name": "Starter",
                "price": 0,
                "currency": "USD",
                "billing_cycle": "MONTHLY",
                "description": "",
                "is_active": True,
            })