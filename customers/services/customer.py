from customers.repositories.customer import CustomerRepository


class CustomerService:

    @staticmethod
    def create_customer(data):

        existing_customer = CustomerRepository.get_by_email(
            data["email"]
        )

        if existing_customer:
            raise ValueError(
                "Customer with this email already exists."
            )

        return CustomerRepository.create(**data)

    @staticmethod
    def list_customers():
        return CustomerRepository.get_all()