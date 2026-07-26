# SubLedger — Project Architecture Map

> A Django REST Framework application for subscription billing, invoicing, payment tracking, and ledger bookkeeping.

---

## Table of Contents
1. [High-Level Architecture](#high-level-architecture)
2. [Apps & Responsibilities](#apps--responsibilities)
3. [Layer Pattern Explained](#layer-pattern-explained)
4. [File-by-File Breakdown](#file-by-file-breakdown)
   - [common](#common-app)
   - [customers](#customers-app)
   - [billing](#billing-app)
   - [ledger](#ledger-app)
   - [config](#config-project-settings)
5. [Cross-App Dependency Map](#cross-app-dependency-map)
6. [Data Model Relationships](#data-model-relationships)
7. [API Endpoint Reference](#api-endpoint-reference)
8. [Request Lifecycle (End-to-End)](#request-lifecycle-end-to-end)

---

## High-Level Architecture

```
HTTP Request
     │
     ▼
config/urls.py          ← Root URL dispatcher
     │
     ├── api/customers/  → customers/urls.py
     ├── api/billing/    → billing/urls.py
     └── api/ledger/     → ledger/urls.py
                │
                ▼
          Views (APIView)
                │
                ▼
         Serializers (validate & serialize)
                │
                ▼
          Services (business logic)
                │
                ▼
        Repositories (DB access)
                │
                ▼
           Models (ORM / DB tables)
```

Each Django app follows a strict **4-layer architecture**:
`View → Service → Repository → Model`

---

## Apps & Responsibilities

| App | Purpose |
|---|---|
| `common` | Shared base model (`id`, `created_at`, `updated_at`) inherited by all models |
| `customers` | Manage customer records |
| `billing` | Manage plans, subscriptions, invoices, and payments |
| `ledger` | Immutable audit trail of all financial events |
| `config` | Django project settings, root URL routing, ASGI/WSGI entry points |

---

## Layer Pattern Explained

| Layer | Folder | Role |
|---|---|---|
| **Model** | `models/` | Defines database schema using Django ORM |
| **Repository** | `repositories/` | All DB queries live here (no raw SQL in services) |
| **Service** | `services/` | Business logic & validation (orchestrates repositories) |
| **Serializer** | `serializers/` | Validates input from HTTP requests; formats output |
| **View** | `views/` | Handles HTTP method dispatch; calls service; returns response |
| **URLs** | `urls.py` | Maps URL patterns to views |

---

## File-by-File Breakdown

---

### `common` App

#### [`common/models/base_model.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/common/models/base_model.py)
- **Class**: `BaseModel(models.Model)`
- **Purpose**: Abstract base class — never creates its own DB table.
- **Fields**: `created_at`, `updated_at` (both auto-set timestamps)
- **Used by**: Every model in the project (`Customer`, `Plan`, `Subscription`, `Invoice`, `PaymentAttempt`, `LedgerEntry`)
- **Link basis**: All models inherit from this to get timestamps for free.

---

### `customers` App

#### [`customers/models/customer.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/customers/models/customer.py)
- **Class**: `Customer(BaseModel)`
- **DB Table**: `customers`
- **Fields**: `name`, `email` (unique + indexed), `is_active`
- **Linked to**: `Subscription` (one Customer → many Subscriptions), `LedgerEntry` (one Customer → many entries)

#### [`customers/repositories/customer.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/customers/repositories/customer.py)
- **Class**: `CustomerRepository`
- **Methods**:
  - `create(**kwargs)` — Inserts a new customer row
  - `get_all()` — Returns all customers as a QuerySet
  - `get_by_email(email)` — Looks up by email (returns `None` if not found)
  - `get_by_id(customer_id)` — Looks up by primary key (returns `None` if not found)
- **Used by**: `CustomerService`, `SubscriptionService`

#### [`customers/services/customer.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/customers/services/customer.py)
- **Class**: `CustomerService`
- **Methods**:
  - `create_customer(data)` — Checks for duplicate email, then creates customer
  - `list_customers()` — Returns all customers
- **Used by**: `CustomerAPIView`

#### [`customers/serializers/customer.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/customers/serializers/customer.py)
- **Class**: `CustomerSerializer(ModelSerializer)`
- **Model**: `Customer`
- **Fields exposed**: `id`, `name`, `email`, `is_active`, `created_at`, `updated_at`
- **Used by**: `CustomerAPIView`

#### [`customers/views/customer.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/customers/views/customer.py)
- **Class**: `CustomerAPIView(APIView)`
- **Methods**:
  - `GET /api/customers/` → `CustomerService.list_customers()`
  - `POST /api/customers/` → validates with `CustomerSerializer` → `CustomerService.create_customer()`

#### [`customers/urls.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/customers/urls.py)
- Maps `""` → `CustomerAPIView`

---

### `billing` App

#### Models

##### [`billing/models/plan.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/models/plan.py)
- **Class**: `Plan(BaseModel)`
- **DB Table**: `plans`
- **Fields**: `name`, `description`, `price` (≥0.01), `currency` (`INR`/`USD`), `billing_cycle` (`MONTHLY`/`QUARTERLY`/`YEARLY`), `is_active`
- **Enums**: `Currency`, `BillingCycle`
- **Linked to**: `Subscription` (one Plan → many Subscriptions)

##### [`billing/models/subscription.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/models/subscription.py)
- **Class**: `Subscription(BaseModel)`
- **DB Table**: `subscriptions`
- **Fields**: `customer` (FK→Customer), `plan` (FK→Plan), `status` (`ACTIVE`/`CANCELLED`/`EXPIRED`), `start_date`, `end_date`
- **Enum**: `SubscriptionStatus`
- **Linked to**: `Invoice` (one Subscription → many Invoices)

##### [`billing/models/invoice.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/models/invoice.py)
- **Class**: `Invoice(BaseModel)`
- **DB Table**: `invoices`
- **Fields**: `subscription` (FK→Subscription), `amount_due`, `amount_paid`, `currency`, `status` (`DRAFT`/`ISSUED`/`PARTIALLY_PAID`/`PAID`), `period_start`, `period_end`, `due_date`
- **Enum**: `InvoiceStatus`
- **Linked to**: `PaymentAttempt` (one Invoice → many payment attempts), `LedgerEntry` (one Invoice → many ledger entries)

##### [`billing/models/payment_attempt.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/models/payment_attempt.py)
- **Class**: `PaymentAttempt(BaseModel)`
- **DB Table**: `payment_attempts`
- **Fields**: `invoice` (FK→Invoice), `amount`, `currency`, `status` (`SUCCESS`/`FAILED`), `provider_reference` (unique), `failure_reason`
- **Enum**: `PaymentStatus`

---

#### Repositories

##### [`billing/repositories/plan.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/repositories/plan.py)
- **Class**: `PlanRepository`
- **Methods**: `create`, `get_by_id`, `get_active_by_id`, `list`, `save`

##### [`billing/repositories/subscription.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/repositories/subscription.py)
- **Class**: `SubscriptionRepository`
- **Methods**: `create`, `get_by_id`, `list` (with `select_related("customer", "plan")`), `get_active_subscription(customer, plan)`, `save`

##### [`billing/repositories/invoice.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/repositories/invoice.py)
- **Class**: `InvoiceRepository`
- **Methods**: `create`, `get_by_id`, `save`, `list` (with `select_related("subscription", "customer")`)

##### [`billing/repositories/payment.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/repositories/payment.py)
- **Class**: `PaymentRepository`
- **Methods**: `create`, `get_by_id`, `list` (with `select_related("invoice")`)

---

#### Services

##### [`billing/services/plan.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/services/plan.py)
- **Class**: `PlanService`
- **Methods**:
  - `create_plan(data)` — Validates price > 0, then creates
  - `list_plans()` — Returns all plans
  - `get_plan(plan_id)` — Returns plan or raises `ValueError`
  - `update_plan(plan_id, data)` — Validates price if changed, updates fields via `setattr`
  - `deactivate_plan(plan_id)` — Sets `is_active = False`
- **Uses**: `PlanRepository`

##### [`billing/services/subscription.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/services/subscription.py)
- **Class**: `SubscriptionService`
- **Methods**:
  - `create_subscription(data)` — Validates customer exists, plan exists and is active, no duplicate active subscription; then creates
  - `list_subscriptions()` — Returns all subscriptions
- **Uses**: `CustomerRepository`, `PlanRepository`, `SubscriptionRepository`
- **Cross-app link**: Calls into `customers` app via `CustomerRepository`

##### [`billing/services/invoice.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/services/invoice.py)
- **Class**: `InvoiceService`
- **Methods**:
  - `generate_invoice(subscription_id)` — Validates subscription is ACTIVE, creates invoice with 30-day period & 7-day due date, **fires ledger event**
  - `list_invoices()` — Returns all invoices
  - `get_invoice(invoice_id)` — Returns invoice or raises `ValueError`
- **Uses**: `SubscriptionRepository`, `InvoiceRepository`, `LedgerService`
- **Cross-app link**: Calls `LedgerService.invoice_created()` → triggers a ledger entry

##### [`billing/services/payment.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/services/payment.py)
- **Class**: `PaymentService`
- **Methods**:
  - `record_payment(data)` — `@transaction.atomic`; validates invoice exists and payment doesn't exceed remaining balance; creates `PaymentAttempt`; updates `invoice.amount_paid` and `invoice.status`; **fires ledger event** (success or failure)
  - `list_payments()` — Returns all payment attempts
  - `get_payment(payment_id)` — Returns payment or raises `ValueError`
- **Uses**: `InvoiceRepository`, `PaymentRepository`, `LedgerService`
- **Cross-app link**: Calls `LedgerService.payment_success()` or `LedgerService.payment_failure()`

---

#### Serializers

##### [`billing/serializers/plan.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/serializers/plan.py)
- `PlanSerializer` — All plan fields; `id`, `created_at`, `updated_at` are read-only

##### [`billing/serializers/subscription.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/serializers/subscription.py)
- `SubscriptionSerializer` — Accepts `customer_id` and `plan_id` as write-only integers (IDs for creation), exposes `status`, `start_date`, `end_date`

##### [`billing/serializers/invoice.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/serializers/invoice.py)
- `InvoiceGenerateSerializer` — Only accepts `subscription_id` (used for the generate endpoint)
- `InvoiceSerializer` — Full invoice fields

##### [`billing/serializers/payment.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/serializers/payment.py)
- `PaymentSerializer` — Accepts `invoice_id` (write-only); exposes amount, status, provider_reference, failure_reason

---

#### Views

##### [`billing/views/plan.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/views/plan.py)
- `PlanAPIView` — `GET` (list), `POST` (create)
- `PlanDetailAPIView` — `GET` (detail), `PUT` (update), `DELETE` (deactivate)

##### [`billing/views/subscription.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/views/subscription.py)
- `SubscriptionAPIView` — `GET` (list), `POST` (create)
- `SubscriptionDetailAPIView` — `GET` (detail by ID)
- `SubscriptionCancelAPIView` — `PUT` (cancel)

##### [`billing/views/invoice.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/views/invoice.py)
- `InvoiceGenerateAPIView` — `POST` (generate invoice from subscription_id)
- `InvoiceAPIView` — `GET` (list)
- `InvoiceDetailAPIView` — `GET` (detail by ID)

##### [`billing/views/payment.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/views/payment.py)
- `PaymentAPIView` — `POST` (record a payment attempt)
- `PaymentListAPIView` — `GET` (list all payments)
- `PaymentDetailAPIView` — `GET` (detail by ID)

#### [`billing/urls.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/billing/urls.py)
- Wires all billing views to their URL patterns under `api/billing/`

---

### `ledger` App

#### [`ledger/models/ledger_entry.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/ledger/models/ledger_entry.py)
- **Class**: `LedgerEntry(BaseModel)`
- **DB Table**: `ledger_entries`
- **Fields**: `customer` (FK→Customer), `invoice` (FK→Invoice), `event` (`INVOICE_CREATED`/`PAYMENT_SUCCESS`/`PAYMENT_FAILURE`), `reference_id` (unique UUID), `metadata` (JSONField)
- **Purpose**: Write-once audit log — every financial event creates a row here
- **Enum**: `LedgerEvent`

#### [`ledger/repositories/ledger.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/ledger/repositories/ledger.py)
- **Class**: `LedgerRepository`
- **Methods**:
  - `create(**kwargs)` — Inserts a new ledger entry
  - `list()` — All entries with `select_related("customer", "invoice")`
  - `get_by_reference(reference_id)` — Lookup by UUID
  - `list_by_customer(customer_id)` — All entries for one customer

#### [`ledger/services/ledger.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/ledger/services/ledger.py)
- **Class**: `LedgerService`
- **Methods**:
  - `invoice_created(customer, invoice)` — Creates `INVOICE_CREATED` ledger entry with a new UUID
  - `payment_success(customer, invoice, payment_attempt)` — Creates `PAYMENT_SUCCESS` entry
  - `payment_failure(customer, invoice, payment_attempt)` — Creates `PAYMENT_FAILURE` entry
  - `list_entries()` — Returns all ledger entries
  - `customer_entries(customer_id)` — Returns ledger entries for one customer
- **Called by**: `InvoiceService` and `PaymentService` (cross-app)

#### [`ledger/serializers/ledger.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/ledger/serializers/ledger.py)
- `LedgerSerializer` — Exposes all fields (`__all__`)

#### [`ledger/views/ledger.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/ledger/views/ledger.py)
- `LedgerAPIView` — `GET /api/ledger/` → all entries
- `CustomerLedgerAPIView` — `GET /api/ledger/<customer_id>/` → entries for one customer

#### [`ledger/urls.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/ledger/urls.py)
- Maps `""` → `LedgerAPIView`, `<int:customer_id>/` → `CustomerLedgerAPIView`

---

### `config` (Project Settings)

#### [`config/urls.py`](file:///e:/Documents/SubLedger_Airtribe_Project_5/config/urls.py)
- Root URL dispatcher. Includes all 3 app URL configs:
  - `api/customers/` → `customers.urls`
  - `api/billing/` → `billing.urls`
  - `api/ledger/` → `ledger.urls`

---

## Cross-App Dependency Map

```
customers.models.Customer
    ▲ (FK)              ▲ (FK)
    │                   │
billing.models          ledger.models.LedgerEntry
Subscription
    ▲ (FK)
    │
billing.models.Invoice
    ▲ (FK)
    │
billing.models.PaymentAttempt


billing.services.InvoiceService  ─────calls──────▶  ledger.services.LedgerService
billing.services.PaymentService  ─────calls──────▶  ledger.services.LedgerService
billing.services.SubscriptionService ──calls──────▶  customers.repositories.CustomerRepository
```

**Rules enforced by the architecture:**
- Services **never** call other app's services directly except `billing` → `ledger` (for event recording)
- Services **never** talk to the DB directly — only through repositories
- Repositories **never** contain business logic

---

## Data Model Relationships

```
BaseModel (abstract)
    └── Customer          (customers)
    └── Plan              (billing)
    └── Subscription      (billing) ─── FK ──▶ Customer
                                    ─── FK ──▶ Plan
    └── Invoice           (billing) ─── FK ──▶ Subscription
    └── PaymentAttempt    (billing) ─── FK ──▶ Invoice
    └── LedgerEntry       (ledger)  ─── FK ──▶ Customer
                                    ─── FK ──▶ Invoice
```

**Cascade behavior**: All FKs use `on_delete=models.PROTECT` — deleting a parent record is blocked if children exist.

---

## API Endpoint Reference

| Method | URL | View | Service Method |
|---|---|---|---|
| GET | `/api/customers/` | `CustomerAPIView` | `list_customers()` |
| POST | `/api/customers/` | `CustomerAPIView` | `create_customer()` |
| GET | `/api/billing/plans/` | `PlanAPIView` | `list_plans()` |
| POST | `/api/billing/plans/` | `PlanAPIView` | `create_plan()` |
| GET | `/api/billing/plans/<id>/` | `PlanDetailAPIView` | `get_plan()` |
| PUT | `/api/billing/plans/<id>/` | `PlanDetailAPIView` | `update_plan()` |
| DELETE | `/api/billing/plans/<id>/` | `PlanDetailAPIView` | `deactivate_plan()` |
| GET | `/api/billing/subscriptions/` | `SubscriptionAPIView` | `list_subscriptions()` |
| POST | `/api/billing/subscriptions/` | `SubscriptionAPIView` | `create_subscription()` |
| GET | `/api/billing/subscriptions/<id>/` | `SubscriptionDetailAPIView` | `get_subscription()` |
| PUT | `/api/billing/subscriptions/<id>/cancel/` | `SubscriptionCancelAPIView` | `cancel_subscription()` |
| GET | `/api/billing/invoices/` | `InvoiceAPIView` | `list_invoices()` |
| POST | `/api/billing/invoices/generate/` | `InvoiceGenerateAPIView` | `generate_invoice()` |
| GET | `/api/billing/invoices/<id>/` | `InvoiceDetailAPIView` | `get_invoice()` |
| POST | `/api/billing/payments/` | `PaymentAPIView` | `record_payment()` |
| GET | `/api/billing/payments/` | `PaymentListAPIView` | `list_payments()` |
| GET | `/api/billing/payments/<id>/` | `PaymentDetailAPIView` | `get_payment()` |
| GET | `/api/ledger/` | `LedgerAPIView` | `list_entries()` |
| GET | `/api/ledger/<customer_id>/` | `CustomerLedgerAPIView` | `customer_entries()` |

---

## Request Lifecycle (End-to-End)

### Example: `POST /api/billing/payments/` (Record a payment)

```
1. config/urls.py         → routes to billing/urls.py
2. billing/urls.py        → routes to PaymentAPIView.post()
3. PaymentAPIView         → validates request body with PaymentSerializer
4. PaymentService         → (atomic transaction)
   ├── InvoiceRepository.get_by_id()     → fetches Invoice from DB
   ├── validates: payment ≤ remaining balance
   ├── PaymentRepository.create()         → inserts PaymentAttempt row
   ├── updates invoice.amount_paid & invoice.status
   ├── InvoiceRepository.save(invoice)    → updates Invoice row
   └── LedgerService.payment_success()
       └── LedgerRepository.create()      → inserts LedgerEntry row
5. Returns PaymentSerializer(payment).data as JSON response
```

### Example: `POST /api/billing/invoices/generate/`

```
1. InvoiceGenerateAPIView → validates subscription_id via InvoiceGenerateSerializer
2. InvoiceService.generate_invoice(subscription_id)
   ├── SubscriptionRepository.get_by_id()    → fetches Subscription
   ├── validates: status == ACTIVE
   ├── InvoiceRepository.create()            → inserts Invoice row
   └── LedgerService.invoice_created()
       └── LedgerRepository.create()         → inserts LedgerEntry row
3. Returns InvoiceSerializer(invoice).data
```
