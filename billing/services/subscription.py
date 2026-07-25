from django.utils import timezone

from billing.models.subscription import SubscriptionStatus
from billing.repositories.plan import PlanRepository
from billing.repositories.subscription import SubscriptionRepository
from customers.repositories.customer import CustomerRepository


class SubscriptionService:

    @staticmethod
    def create_subscription(data):

        customer = CustomerRepository.get_by_id(
            data["customer_id"]
        )

        if not customer:
            raise ValueError("Customer not found.")

        plan = PlanRepository.get_by_id(
            data["plan_id"]
        )

        if not plan:
            raise ValueError("Plan not found.")

        if not plan.is_active:
            raise ValueError(
                "Cannot subscribe to an inactive plan."
            )

        existing = SubscriptionRepository.get_active_subscription(
            customer,
            plan,
        )

        if existing:
            raise ValueError(
                "Customer already has an active subscription."
            )

        kwargs = {
            "customer": customer,
            "plan": plan,
            "status": data.get("status", SubscriptionStatus.ACTIVE),
            "end_date": data.get("end_date"),
        }

        if "start_date" in data:
            kwargs["start_date"] = data["start_date"]

        return SubscriptionRepository.create(**kwargs)