from billing.repositories.plan import PlanRepository


class PlanService:

    @staticmethod
    def create_plan(data):
        return PlanRepository.create(**data)

    @staticmethod
    def list_plans():
        return PlanRepository.list()
