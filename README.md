# SubLedger - Customers Architecture

This document describes the architectural flow and design patterns used in the SubLedger project. 

## Architectural Flow

```mermaid
graph TD
    Client[Client] -->|HTTP Request| URL[URL Routing]
    URL -->|Routing| View[View / ViewSet]
    View -->|Deserialization & Validation| Serializer[Serializer]
    Serializer -->|Valid Data| Service[Service Layer]
    Service -->|Business Logic / Rules| Repository[Repository Layer]
    Repository -->|Database Queries / Actions| Models[Django Models]
    Models -->|SQL Queries| DB[(Database)]

    style Client fill:#f9f,stroke:#333,stroke-width:2px
    style DB fill:#bbf,stroke:#333,stroke-width:2px
    style Service fill:#f96,stroke:#333,stroke-width:2px
    style Repository fill:#bfb,stroke:#333,stroke-width:2px
```

### Layer Breakdown

1. **Client**
   * The client (frontend, mobile app, or external API client) initiates an HTTP request (GET, POST, PUT, DELETE).

2. **URL Routing (`urls.py`)**
   * Maps incoming HTTP request paths to their corresponding views or viewsets.

3. **View / ViewSet (`views.py`)**
   * Orchestrates the request-response lifecycle. It receives the request, delegates input validation to the serializer, calls the appropriate service method, and returns the response.

4. **Serializer / Validator (`serializers.py`)**
   * Deserializes request data, validates inputs according to schema and type rules, and serializes Python model instances back to JSON.

5. **Service Layer (`services.py`)**
   * Contains the core domain business rules and use cases. This layer handles logical validations, orchestrates repository operations, and enforces transaction boundaries. It does not deal with HTTP concerns or direct SQL/ORM operations.

6. **Repository Layer (`repositories.py`)**
   * Abstracts database access and queries. It decouples the service layer from direct Django ORM operations, allowing for cleaner testing and modular data queries.

7. **Models (`models.py`)**
   * Defines the database schema, field types, validation rules at the DB level, and relationships (using Django ORM).

8. **Database**
   * The persistent data store (e.g., SQLite, PostgreSQL).
