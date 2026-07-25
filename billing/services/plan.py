from billing.repositories.plan import PlanRepository


class PlanService:

    @staticmethod
    def create_plan(data):

        if data["price"] <= 0:
            raise ValueError(
                "Plan price must be greater than zero."
            )

        return PlanRepository.create(**data)

    @staticmethod
    def list_plans():
        return PlanRepository.list()

    @staticmethod
    def get_plan(plan_id):

        plan = PlanRepository.get_by_id(plan_id)

        if not plan:
            raise ValueError("Plan not found.")

        return plan

    @staticmethod
    def update_plan(plan_id, data):

        plan = PlanRepository.get_by_id(plan_id)

        if not plan:
            raise ValueError("Plan not found.")

        if "price" in data and data["price"] <= 0:
            raise ValueError(
                "Plan price must be greater than zero."
            )

        for field, value in data.items():
            setattr(plan, field, value)

        return PlanRepository.save(plan)

    @staticmethod
    def deactivate_plan(plan_id):

        plan = PlanRepository.get_by_id(plan_id)

        if not plan:
            raise ValueError("Plan not found.")

        plan.is_active = False

        return PlanRepository.save(plan)