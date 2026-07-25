from billing.models.subscription import SubscriptionStatus
from billing.models.subscription import Subscription


class SubscriptionRepository:

    @staticmethod
    def create(**kwargs):
        return Subscription.objects.create(**kwargs)

    @staticmethod
    def get_by_id(subscription_id):
        return Subscription.objects.filter(
            id=subscription_id
        ).first()

    @staticmethod
    def list():
        return Subscription.objects.select_related( # Performing SQL join
            "customer",
            "plan",
        )

    @staticmethod
    def get_active_subscription(customer, plan):
        return Subscription.objects.filter(
            customer=customer,
            plan=plan,
            status=SubscriptionStatus.ACTIVE,
        ).first()
    
    @staticmethod
    def save(subscription):
        subscription.save()
        return subscription