# Database schema

```mermaid
erDiagram
    BOOKS ||--o{ LOANS : "is lent in"
    MEMBERS ||--o{ LOANS : "borrows"
    BOOKS {
        int id PK
        text title
        text author
        int copies
    }
    MEMBERS {
        int id PK
        text name
        text reg_no UK
    }
    LOANS {
        int id PK
        int book_id FK
        int member_id FK
        text issued_on
        text due_on
        text returned_on
    }
```

## Design decisions
- **Availability is computed, not stored.** `available = copies − open loans`.
  Storing a separate counter would risk it drifting out of sync.
- **Loans are never deleted.** A return sets `returned_on`, so the table is a
  full borrowing history.
- **Dates are ISO strings** (`YYYY-MM-DD`), which sort correctly as text, so
  `due_on < today` works directly in SQL.
- **All queries are parameterised** (`?` placeholders) to prevent SQL injection.

## Business rules
| Rule | Value |
|------|-------|
| Loan period | 14 days |
| Late fine | Rs 2 per day after the due date |
| Registration number | Must be unique |
