# System Architecture Overview - Hungry Ho

```mermaid
graph TB
    subgraph Client["Client Layer"]
        WEB["Web Browser"]
        MOBILE["Expo Mobile App"]
        PWA["PWA Install"]
    end

    subgraph Backend["Django Backend"]
        VIEWS["Views & Routes"]
        CACHE["Cache Layer"]
        DB["SQLite Database"]
    end

    subgraph External["External Services"]
        MEAL["TheMealDB API"]
    end

    WEB -->|HTTP/HTTPS| VIEWS
    MOBILE -->|HTTP/REST| VIEWS
    PWA -->|Offline First| VIEWS
    VIEWS -->|Query/Store| DB
    VIEWS -->|Get/Set| CACHE
    VIEWS -->|API Calls| MEAL
    CACHE -->|Cache Hit| VIEWS
    DB -->|Retrieve| VIEWS
```
