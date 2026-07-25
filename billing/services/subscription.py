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

        return SubscriptionRepository.create(
            customer=customer,
            plan=plan,
            status=data["status"],
            start_date=data["start_date"],
            end_date=data.get("end_date"),
        )

    @staticmethod
    def list_subscriptions():

        return SubscriptionRepository.list()