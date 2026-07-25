from billing.models.plan import Plan


class PlanRepository:

    @staticmethod
    def create(**kwargs):
        return Plan.objects.create(**kwargs)

    @staticmethod
    def get_by_id(plan_id):
        return Plan.objects.filter(id=plan_id).first()

    @staticmethod
    def get_active_by_id(plan_id):
        return Plan.objects.filter(
            id=plan_id,
            is_active=True,
        ).first()

    @staticmethod
    def list():
        return Plan.objects.all()

    @staticmethod
    def save(plan):
        plan.save()
        return plan