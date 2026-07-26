# SubLedger

A robust, production-grade Django REST Framework engine for subscription management, automated invoice generation, payment processing, and immutable ledger bookkeeping.

---

## Overview

**SubLedger** is designed to manage the full lifecycle of recurring billing applications. It handles customer registration, plan configurations, active subscription tracking, automated invoice generation with due dates, payment attempt processing, and an immutable ledger audit trail that logs every financial state transition.

The system uses a strict **4-layer architectural pattern** (`View → Serializer → Service → Repository → Model`) to ensure clear separation of concerns, complete testability, and high data integrity.

---

## Features

- **Customer Management**: Register and track customer accounts with strict email uniqueness enforcement.
- **Subscription Plans**: Flexible pricing models with multiple currencies (`INR`, `USD`) and billing cycles (`MONTHLY`, `QUARTERLY`, `YEARLY`). Supports plan deactivation.
- **Subscription Lifecycle**: Manage subscriptions with validations preventing duplicate active subscriptions for the same customer/plan or subscribing to inactive plans.
- **Automated Invoice Generation**: Generate invoices for active subscriptions with automatic 30-day billing periods and 7-day due dates.
- **Payment Processing**: Process payment attempts with validation against overpayment, automatic invoice status calculation (`PARTIALLY_PAID`, `PAID`), and failure tracking.
- **Immutable Financial Ledger**: Real-time write-once audit log recording `INVOICE_CREATED`, `PAYMENT_SUCCESS`, and `PAYMENT_FAILURE` events with unique UUID reference IDs.

---

## Tech Stack

- **Language**: Python 3.10+ / 3.13
- **Framework**: Django 5.2, Django REST Framework (DRF)
- **Database**: PostgreSQL 16 (Docker) / SQLite (Local Fallback)
- **Containerization**: Docker & Docker Compose
- **Testing**: Django `TestCase` unit test framework

---

## Architecture

SubLedger enforces a strict **4-Layer Layered Architecture**:

```mermaid
graph TD
    Client[Client / HTTP] -->|HTTP Request| View[View Layer - views.py]
    View -->|Validation| Serializer[Serializer Layer - serializers.py]
    Serializer -->|Validated Data| Service[Service Layer - services.py]
    Service -->|Business Logic| Repository[Repository Layer - repositories.py]
    Repository -->|Database Queries| Model[Model Layer - models.py]
    Model -->|ORM SQL| DB[(Database)]

    style Client fill:#f9f,stroke:#333,stroke-width:2px
    style DB fill:#bbf,stroke:#333,stroke-width:2px
    style Service fill:#f96,stroke:#333,stroke-width:2px
    style Repository fill:#bfb,stroke:#333,stroke-width:2px
```

### Layer Responsibilities

1. **View Layer (`views/`)**: Handles HTTP requests, delegates payload validation to serializers, calls service methods, and formats HTTP responses.
2. **Serializer Layer (`serializers/`)**: Performs schema validation, deserializes JSON request payloads, and formats model outputs.
3. **Service Layer (`services/`)**: Enforces domain business rules, manages atomic transactions (`@transaction.atomic`), and orchestrates repository operations and cross-app event dispatches.
4. **Repository Layer (`repositories/`)**: Encapsulates all Django ORM database queries, isolating SQL logic from business rules.
5. **Model Layer (`models/`)**: Defines database schemas, field constraints, enums, and foreign key relationships.

---

## Project Structure

```text
SubLedger_Airtribe_Project_5/
├── billing/                      # Billing app (Plans, Subscriptions, Invoices, Payments)
│   ├── migrations/               # App database migrations
│   ├── models/                   # Django models (Plan, Subscription, Invoice, PaymentAttempt)
│   ├── repositories/             # Database query layer
│   ├── serializers/              # Request payload validation & serialization
│   ├── services/                 # Business logic implementation
│   ├── tests/                    # Unit test suites (test_plan, test_subscription, etc.)
│   ├── views/                    # API view controllers
│   └── urls.py                   # Billing routing definitions
├── common/                       # Shared components
│   └── models/
│       └── base_model.py         # Abstract BaseModel (id, created_at, updated_at)
├── customers/                    # Customer management app
│   ├── models/                   # Customer model
│   ├── repositories/             # Customer database access
│   ├── serializers/              # Customer serializers
│   ├── services/                 # Customer business logic
│   ├── tests/                    # Customer unit tests
│   ├── views/                    # Customer API views
│   └── urls.py                   # Customer endpoint routing
├── ledger/                       # Audit ledger app
│   ├── models/                   # LedgerEntry model & LedgerEvent enum
│   ├── repositories/             # Ledger database access
│   ├── serializers/              # Ledger serializers
│   ├── services/                 # Ledger audit service
│   ├── views/                    # Ledger API views
│   └── urls.py                   # Ledger endpoint routing
├── config/                       # Project settings and root URL dispatcher
│   ├── settings.py
│   └── urls.py
├── Dockerfile                    # Container build configuration
├── docker-compose.yml            # Multi-container orchestrator (Django API + PostgreSQL)
├── .dockerignore                 # Docker build exclusion rules
├── .env                          # Environment configuration variables
├── manage.py
└── requirements.txt
```

---

## Database Design

All models inherit from `BaseModel`, providing auto-updating `created_at` and `updated_at` timestamps. All Foreign Keys use `on_delete=models.PROTECT` to prevent accidental deletion of parent records.

```mermaid
erDiagram
    Customer ||--o{ Subscription : "has"
    Customer ||--o{ Invoice : "billed to"
    Customer ||--o{ LedgerEntry : "audited in"
    Plan ||--o{ Subscription : "defines"
    Subscription ||--o{ Invoice : "generates"
    Invoice ||--o{ PaymentAttempt : "receives"
    Invoice ||--o{ LedgerEntry : "audited in"

    Customer {
        bigint id PK
        string name
        string email UK
        boolean is_active
        datetime created_at
    }

    Plan {
        bigint id PK
        string name
        decimal price
        string currency
        string billing_cycle
        boolean is_active
    }

    Subscription {
        bigint id PK
        bigint customer_id FK
        bigint plan_id FK
        string status
        date start_date
        date end_date
    }

    Invoice {
        bigint id PK
        bigint subscription_id FK
        bigint customer_id FK
        decimal amount_due
        decimal amount_paid
        string currency
        string status
        date period_start
        date period_end
        date due_date
    }

    PaymentAttempt {
        bigint id PK
        bigint invoice_id FK
        decimal amount
        string currency
        string status
        string provider_reference UK
        string failure_reason
    }

    LedgerEntry {
        bigint id PK
        bigint customer_id FK
        bigint invoice_id FK
        string event
        string reference_id UK
        json metadata
    }
```

---

## Business Rules

1. **Unique Customer Email**: Duplicate customer emails are rejected at both service and database levels.
2. **Plan Price Constraint**: Plan prices must be strictly greater than `0.00`.
3. **Active Plan Requirement**: Customers cannot subscribe to inactive plans (`is_active=False`).
4. **Single Active Subscription**: A customer cannot have more than one `ACTIVE` subscription for the exact same plan.
5. **Active Subscription Invoice Generation**: Invoices can only be generated for subscriptions with `status = "ACTIVE"`.
6. **Overpayment Prevention**: Payment amounts cannot exceed the remaining unpaid balance (`amount_due - amount_paid`).
7. **Payment State Integrity**:
   - **`SUCCESS`**: Increments `invoice.amount_paid`. If `amount_paid == amount_due`, updates status to `PAID`, otherwise `PARTIALLY_PAID`. Triggers `PAYMENT_SUCCESS` ledger log.
   - **`FAILED`**: Leaves `invoice.amount_paid` and `invoice.status` untouched. Triggers `PAYMENT_FAILURE` ledger log.
8. **Immutable Ledger Audit Trail**: Every invoice creation and payment attempt records an immutable `LedgerEntry` with a unique UUID `reference_id`.

---

## API Endpoints

### 1. Customers (`/api/customers/`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/customers/` | List all registered customers |
| `POST` | `/api/customers/` | Register a new customer |

### 2. Plans (`/api/billing/plans/`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/billing/plans/` | List all billing plans |
| `POST` | `/api/billing/plans/` | Create a new billing plan |
| `GET` | `/api/billing/plans/<plan_id>/` | Retrieve details of a plan |
| `PUT` | `/api/billing/plans/<plan_id>/` | Update plan details |
| `DELETE` | `/api/billing/plans/<plan_id>/` | Soft-deactivate a billing plan |

### 3. Subscriptions (`/api/billing/subscriptions/`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/billing/subscriptions/` | List all customer subscriptions |
| `POST` | `/api/billing/subscriptions/` | Create a new subscription |
| `GET` | `/api/billing/subscriptions/<subscription_id>/` | Retrieve subscription details |
| `PUT` | `/api/billing/subscriptions/<subscription_id>/cancel/` | Cancel an active subscription |

### 4. Invoices (`/api/billing/invoices/`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/billing/invoices/` | List all generated invoices |
| `POST` | `/api/billing/invoices/generate/` | Generate an invoice for an active subscription |
| `GET` | `/api/billing/invoices/<invoice_id>/` | Retrieve invoice details |

### 5. Payments (`/api/billing/payments/`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/billing/payments/` | List all payment attempts |
| `POST` | `/api/billing/payments/` | Record a payment attempt (`SUCCESS` or `FAILED`) |
| `GET` | `/api/billing/payments/<payment_id>/` | Retrieve payment attempt details |

### 6. Audit Ledger (`/api/ledger/`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/ledger/` | List all audit ledger entries across system |
| `GET` | `/api/ledger/customer/<customer_id>/` | List audit ledger entries for a specific customer |

---

## Running the Project

### Prerequisites

- **Option A (Docker)**: Docker Desktop & Docker Compose
- **Option B (Local)**: Python 3.10+ & Virtual Environment (`venv`)

---

### Option 1: Running with Docker Compose (Recommended - PostgreSQL)

1. **Clone the repository & enter workspace**:
   ```bash
   cd SubLedger_Airtribe_Project_5
   ```

2. **Start containers via Docker Compose**:
   ```bash
   docker compose up --build
   ```
   This will:
   - Spin up a **PostgreSQL 16** database container (`subledger-db`) on port `5432`
   - Build the **Python 3.13 / Django API** container (`subledger-api`)
   - Automatically run migrations (`python manage.py migrate`)
   - Start the server on `http://localhost:8000/`

3. **Stop containers**:
   ```bash
   docker compose down
   ```

---

### Option 2: Running Locally (SQLite Fallback)

1. **Clone the repository & enter workspace**:
   ```bash
   cd SubLedger_Airtribe_Project_5
   ```

2. **Create and activate a virtual environment**:
   ```bash
   # Windows PowerShell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Start the development server**:
   ```bash
   python manage.py runserver
   ```
   The API will be available at `http://127.0.0.1:8000/`.

---

## Running Tests

The application includes unit tests for business logic across all modules.

To run the complete test suite:

```bash
python manage.py test
```

To run tests for a specific module:

```bash
# Test Customer business rules
python manage.py test customers.tests

# Test Billing business rules
python manage.py test billing.tests
```

---

## Sample Workflow

Below is an end-to-end API walkthrough to demonstrate the application flow:

### 1. Create a Customer
`POST /api/customers/`
```json
{
  "name": "Jane Doe",
  "email": "jane@example.com"
}
```

### 2. Create a Plan
`POST /api/billing/plans/`
```json
{
  "name": "Pro Monthly",
  "price": "49.99",
  "currency": "USD",
  "billing_cycle": "MONTHLY",
  "description": "Full access pro plan"
}
```

### 3. Subscribe Customer to Plan
`POST /api/billing/subscriptions/`
```json
{
  "customer_id": 1,
  "plan_id": 1
}
```

### 4. Generate an Invoice
`POST /api/billing/invoices/generate/`
```json
{
  "subscription_id": 1
}
```

### 5. Record a Successful Payment
`POST /api/billing/payments/`
```json
{
  "invoice_id": 1,
  "amount": "49.99",
  "currency": "USD",
  "status": "SUCCESS",
  "provider_reference": "PAY-REF-99001"
}
```

### 6. Query Customer Audit Ledger
`GET /api/ledger/customer/1/`
```json
[
  {
    "id": 2,
    "event": "PAYMENT_SUCCESS",
    "reference_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "metadata": {
      "payment_attempt_id": 1
    },
    "customer": 1,
    "invoice": 1
  },
  {
    "id": 1,
    "event": "INVOICE_CREATED",
    "reference_id": "b2c3d479-58cc-4372-a567-f47ac10b58cc",
    "metadata": {
      "invoice_id": 1
    },
    "customer": 1,
    "invoice": 1
  }
]
```

---

## Future Improvements

- **Webhooks & Payment Gateway Integrations**: Integration with Stripe, Razorpay, or PayPal webhook listeners.
- **Automated Billing Engine**: Celery / Redis background worker to auto-generate recurring invoices on due dates.
- **Tax & Discount Support**: Add tax rate calculation (GST/VAT) and promotional coupon code discounting.
- **Multi-Currency Conversion**: Automatic exchange rate handling across multiple international currencies.
- **PDF Invoice Export**: Generate downloadable PDF invoices for customer accounting.
