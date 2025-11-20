# Authentication Sequence Diagram - Hungry Ho

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Django as Django Backend
    participant Database as SQLite DB
    participant Sessions as Session Store

    Note over User,Sessions: User Registration
    User->>Browser: Fills registration form
    Browser->>Django: POST /register
    Django->>Database: Query for existing user
    Database-->>Django: No user found
    Django->>Django: Hash password & create User
    Django->>Database: Save new User
    Database-->>Django: User created

    Note over User,Sessions: User Login
    User->>Browser: Enter username & password
    Browser->>Django: POST /login
    Django->>Database: Query User by username
    Database-->>Django: User found
    Django->>Django: Verify password hash
    alt Password matches
        Django->>Sessions: Create session token
        Sessions-->>Django: Session stored
        Django->>Browser: Set cookie & redirect
        Browser-->>User: Logged in
    else Password incorrect
        Django->>Browser: Display error
        Browser-->>User: Invalid credentials
    end

    Note over User,Sessions: Protected Page Access
    User->>Browser: Click Profile link
    Browser->>Django: GET /profile
    Django->>Sessions: Verify session
    Sessions-->>Django: Session valid
    Django->>Database: Query UserProfile
    Database-->>Django: User data
    Django->>Browser: Render profile.html
    Browser-->>User: Display profile
```
