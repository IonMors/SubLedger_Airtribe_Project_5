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
    

    @staticmethod
    def get_customer(customer_id):

        customer = CustomerRepository.get_by_id(
            customer_id
        )

        if not customer:
            raise ValueError(
                "Customer not found."
            )

        return customer


    @staticmethod
    def update_customer(customer_id, data):

        customer = CustomerRepository.get_by_id(
            customer_id
        )

        if not customer:
            raise ValueError(
                "Customer not found."
            )

        for field, value in data.items():
            setattr(customer, field, value)

        customer.save()

        return customer


    @staticmethod
    def deactivate_customer(customer_id):

        customer = CustomerRepository.get_by_id(
            customer_id
        )

        if not customer:
            raise ValueError(
                "Customer not found."
            )

        customer.is_active = False

        customer.save()

        return customer