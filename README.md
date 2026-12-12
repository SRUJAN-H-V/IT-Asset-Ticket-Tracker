
# IT Asset & Ticket Tracker

A web-based IT service management application designed to
manage organizational IT assets, employees, technicians,
and technical support tickets through a centralized
dashboard.

## Overview

Organizations need an efficient way to monitor their
IT equipment, track asset assignments, and manage
technical support requests.

The IT Asset & Ticket Tracker provides an integrated
platform for managing these operations while maintaining
database consistency and providing useful operational
statistics.

## Features

### User Management

- Create, view, update and delete users.
- Maintain employee, technician and administrator records.
- Search users by name, email and department.
- Filter users by role.
- Validate email addresses and prevent duplicate records.
- Protect existing technician relationships during role changes.

### Asset Management

- Register and manage IT assets.
- Track asset tags, serial numbers, brands and models.
- Assign assets to users.
- Monitor asset availability and maintenance status.
- Search and filter assets by status, type and brand.
- Prevent duplicate asset tags and serial numbers.
- Automatically release assigned assets when users are deleted.

### Ticket Management

- Create, view, update and delete support tickets.
- Assign tickets to technicians.
- Associate tickets with IT assets when required.
- Track ticket priorities and statuses.
- Reassign technicians and assets.
- Search tickets using titles, descriptions and relationship names.
- Filter tickets by status and priority.
- Automatically reopen active tickets when their technician is deleted.

### Dashboard and Analytics

- Asset overview and status statistics.
- Ticket overview and priority statistics.
- Asset status distribution charts.
- Ticket status distribution charts.
- Assets grouped by type.
- Tickets grouped by department.
- Dashboard refresh functionality.
- Last updated timestamp.

### User Interface

- Responsive sidebar navigation.
- Active page highlighting.
- Consistent forms and tables.
- Status, priority and role badges.
- Custom deletion confirmation dialogs.
- Responsive layouts.
- User-friendly success and error messages.

### Reliability and Testing

- SQLite foreign key enforcement.
- Transaction rollback and connection cleanup.
- Backend data validation.
- Centralized database error handling.
- Automated regression testing.
- Isolated temporary databases for tests.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| API | REST |
| Testing | Python unittest, Flask test client |
| Version Control | Git and GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Web Browser] --> B[HTML CSS JavaScript]
    B --> C[Flask Application]
    C --> D[User Routes]
    C --> E[Asset Routes]
    C --> F[Ticket Routes]
    C --> G[Dashboard Routes]
    D --> H[User Model]
    E --> I[Asset Model]
    F --> J[Ticket Model]
    G --> K[Dashboard Model]
    H --> L[SQLite Database]
    I --> L
    J --> L
    K --> L
```

## Project Structure

```text
IT-Asset-Ticket-Tracker/
|
|-- app.py
|-- requirements.txt
|-- README.md
|-- .gitignore
|
|-- database/
|   |-- database.py
|   |-- schema.sql
|   `-- app.db (generated locally)
|
|-- models/
|   |-- user.py
|   |-- asset.py
|   |-- ticket.py
|   `-- dashboard.py
|
|-- routes/
|   |-- user_routes.py
|   |-- asset_routes.py
|   |-- ticket_routes.py
|   `-- dashboard_routes.py
|
|-- templates/
|   |-- navbar.html
|   |-- dashboard.html
|   |-- users.html
|   |-- assets.html
|   `-- tickets.html
|
|-- static/
|   |-- css/
|   |   |-- dashboard.css
|   |   `-- navbar.css
|   |
|   `-- js/
|       |-- common.js
|       |-- dashboard.js
|       |-- users.js
|       |-- assets.js
|       `-- tickets.js
|
`-- tests/
    `-- test_app.py
```

## Database Design

The application uses a relational SQLite database.

| Table | Purpose |
|---|---|
| users | Stores employee, technician and administrator records |
| assets | Stores IT equipment and assignment information |
| tickets | Stores technical support requests |
| maintenance | Schema reserved for future maintenance management |

### Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ ASSETS : assigned_to
    USERS ||--o{ TICKETS : reports
    USERS o|--o{ TICKETS : handles
    ASSETS o|--o{ TICKETS : associated_with
    ASSETS ||--o{ MAINTENANCE : receives
    TICKETS o|--o{ MAINTENANCE : references
```

## Installation and Setup

### Prerequisites

- Python 3.10 or newer
- Git
- A modern web browser

### 1. Clone the repository

```bash
git clone https://github.com/SRUJAN-H-V/IT-Asset-Ticket-Tracker.git

cd IT-Asset-Ticket-Tracker
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the application

```bash
python app.py
```

The SQLite database is automatically initialized
when the application starts.

### 6. Open the application

Visit:

http://127.0.0.1:5000/

## Application Pages

| Page | URL |
|---|---|
| Dashboard | /dashboard |
| User Management | /users-page |
| Asset Management | /assets-page |
| Ticket Management | /tickets-page |

## REST API

### Users

| Method | Endpoint | Description |
|---|---|---|
| GET | /users | Retrieve all users |
| POST | /users | Create a user |
| GET | /users/{id} | Retrieve a user |
| PUT | /users/{id} | Update a user |
| DELETE | /users/{id} | Delete a user |

### Assets

| Method | Endpoint | Description |
|---|---|---|
| GET | /assets | Retrieve and filter assets |
| POST | /assets | Create an asset |
| GET | /assets/{id} | Retrieve an asset |
| PUT | /assets/{id} | Update an asset |
| DELETE | /assets/{id} | Delete an asset |

### Tickets

| Method | Endpoint | Description |
|---|---|---|
| GET | /tickets | Retrieve and filter tickets |
| POST | /tickets | Create a ticket |
| GET | /tickets/{id} | Retrieve a ticket |
| PUT | /tickets/{id} | Update a ticket |
| DELETE | /tickets/{id} | Delete a ticket |

### Dashboard

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/dashboard | Retrieve dashboard statistics |

## Automated Testing

The project includes 40 automated regression test methods
covering CRUD operations, validation, database relationships,
dashboard statistics and transaction reliability.

Run all tests using:

```bash
python -m unittest discover -s tests -v
```

Each test uses an isolated temporary SQLite database.

Existing application records are not modified during testing.

The test suite verifies backend functionality and HTTP
responses. Browser-based JavaScript interactions and visual
layouts require separate verification.

## Ticket Workflow

Typical ticket lifecycle:

Open -> Assigned -> In Progress -> Resolved -> Closed

This represents the intended operational workflow.
The current implementation validates statuses and
required technician relationships but does not enforce
every possible status transition.

## Asset Statuses

- Available
- Assigned
- Under Repair
- Retired

## Ticket Priorities

- Low
- Medium
- High
- Critical

## User Roles

- Employee
- Technician
- Admin

Roles currently represent user classifications.
Authentication and role-based access control are not
implemented.

## Data Integrity

The application implements:

- Unique email, asset tag and serial number constraints.
- Foreign key relationships.
- Transaction rollback.
- Database connection cleanup.
- Input validation.
- Relationship consistency handling during user deletion.
- Protection against invalid technician role changes.

## Current Scope and Limitations

This project is designed for local development and
academic demonstration.

- Authentication and authorization are not implemented.
- Maintenance management is represented in the database
  schema but does not have a dedicated interface.
- SQLite is used for local data storage.
- The Flask development server is not intended for
  public production deployment.

## Future Enhancements

- Secure authentication and role-based permissions.
- Dedicated maintenance management.
- Email notifications for ticket updates.
- Asset lifecycle history.
- CSV and PDF report exports.
- Deployment using a production WSGI server.

## Author

Developed by Srujan H V.

GitHub: https://github.com/SRUJAN-H-V

## Project Status

Core application implemented for local academic use,
with automated backend regression testing.



## Demonstration Data

To populate the application with realistic sample data:

```bash
python seed_demo.py
```

The script generates:

- 10 employees
- 4 technicians
- 2 administrators
- 30 IT assets
- 40 support tickets

Existing records are preserved. Repeated execution
avoids duplicate demonstration records using
identifiable demo record keys.

The generated SQLite database remains local and
is excluded from version control.
