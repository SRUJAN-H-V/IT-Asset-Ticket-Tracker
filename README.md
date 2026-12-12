
# IT Asset & Ticket Tracker

A full-stack, role-based IT service management application
designed to manage organizational IT assets, employees,
technicians and technical support tickets through a
centralized platform.

The application provides secure authentication, role-based
access control, personalized workspaces, operational analytics
and automated testing.

## Overview

Organizations need an efficient way to monitor their IT
equipment, track asset assignments and manage technical
support requests.

The IT Asset & Ticket Tracker provides an integrated platform
for managing these operations while maintaining database
consistency, enforcing user permissions and providing useful
operational statistics.

The system supports three distinct user roles:

- Administrator
- Technician
- Employee

Each role has access to the functionality and records
appropriate to its responsibilities.

## Features

### Authentication and Security

- Secure login and logout.
- Password hashing using Werkzeug.
- Flask session-based authentication.
- Eight-hour session lifetime.
- Cross-Site Request Forgery (CSRF) protection.
- Database-backed login attempt rate limiting.
- Administrator-controlled password management.
- Administrator password verification before resetting passwords.
- Session invalidation following password changes.
- Protection against administrator self-deletion.
- Protection against administrator self-demotion.
- Protection against removal of the last administrator
  with configured login credentials.
- Expired session handling.
- Security response headers.
- Server-side authorization.

### Role-Based Access Control

The application implements role-based access control (RBAC)
for administrators, technicians and employees.

Permissions are enforced on the backend rather than relying
only on frontend restrictions.

- Role-specific navigation.
- Automatic workspace redirection after login.
- Restricted access to administrative APIs.
- Record-level ownership validation.
- Prevention of unauthorized ticket modifications.
- Prevention of unauthorized asset access.
- Role-specific ticket management operations.

### Administrator Workspace

Administrators have access to the centralized management
interface.

- Dashboard and operational analytics.
- User management.
- Asset management.
- Ticket management.
- Technician assignment.
- User password configuration.
- User role management.
- System-wide search and filtering.

### Employee Workspace

Employees have access to a personalized workspace.

- View personal account information.
- View assigned IT assets.
- Submit technical support tickets.
- Associate tickets with personally assigned assets.
- Track submitted ticket statuses.
- View assigned technicians.
- View personal ticket statistics.
- Access active and resolved ticket information.

Employees cannot access administrative APIs, assign
technicians or modify other users' records.

### Technician Workspace

Technicians have access to a personalized technical
support workspace.

- View personally assigned IT assets.
- Submit personal support tickets.
- Track personally submitted tickets.
- View support tickets assigned to them.
- Review ticket descriptions and reporter information.
- Start assigned technical support work.
- Resolve support tickets.
- Monitor assigned and pending work statistics.

Technicians can update the status of tickets assigned to
them without modifying protected ticket fields.

### User Management

- Create, view, update and delete users.
- Maintain employee, technician and administrator records.
- Search users by name, email and department.
- Filter users by role.
- Validate email addresses.
- Prevent duplicate email records.
- Configure and reset user passwords.
- Protect existing technician relationships during role changes.
- Protect administrator accounts from accidental lockout.

### Asset Management

- Register and manage IT assets.
- Track asset tags, serial numbers, brands and models.
- Record asset purchase dates.
- Assign assets to users.
- Monitor asset availability and repair status.
- Search and filter assets by status, type and brand.
- Prevent duplicate asset tags and serial numbers.
- Automatically release assigned assets when users are deleted.
- Restrict employees to their personally assigned assets.

### Ticket Management

- Create, view, update and delete support tickets.
- Assign tickets to technicians.
- Associate tickets with IT assets when required.
- Track ticket priorities and statuses.
- Reassign technicians and assets.
- Search tickets using titles, descriptions and relationship names.
- Filter tickets by status and priority.
- Automatically reopen active tickets when their technician
  is deleted.
- Enforce record-level ticket permissions.
- Support controlled technician status transitions.

### Dashboard and Analytics

- Total asset statistics.
- Assigned and available asset statistics.
- Assets under repair and retired asset statistics.
- Total support ticket statistics.
- Ticket status distribution.
- High and critical priority ticket statistics.
- Asset status distribution charts.
- Ticket status distribution charts.
- Assets grouped by type.
- Tickets grouped by department.
- Dashboard refresh functionality.
- Last updated timestamp.

### User Interface

- Professional login interface.
- Responsive sidebar navigation.
- Role-specific workspaces.
- Active page highlighting.
- Account information and logout functionality.
- Consistent forms and tables.
- Status, priority and role badges.
- Custom deletion confirmation dialogs.
- Password management dialog.
- Responsive layouts.
- User-friendly success and error messages.

### Reliability and Testing

- SQLite foreign key enforcement.
- Transaction rollback.
- Database connection cleanup.
- Backend input validation.
- Centralized database error handling.
- Administrator account protection.
- Automated regression testing.
- Automated authentication testing.
- Automated authorization testing.
- Automated security testing.
- Isolated temporary databases for tests.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Template Engine | Jinja2 |
| Backend | Python, Flask |
| Database | SQLite |
| Database Access | Python sqlite3 |
| API Architecture | REST |
| Authentication | Flask Sessions |
| Password Security | Werkzeug |
| Authorization | Role-Based Access Control |
| Testing | Python unittest, Flask test client |
| Version Control | Git and GitHub |

## System Architecture

The application follows a layered architecture that separates
the user interface, request handling, business logic and
database operations.

```mermaid
flowchart TD
    A[Web Browser] --> B[HTML CSS JavaScript and Jinja2]
    B --> C[Flask Application]

    C --> D[Authentication and Session Validation]
    D --> E[CSRF Protection]
    E --> F[Role-Based Access Control]

    F --> G[Administrator Workspace]
    F --> H[Employee Workspace]
    F --> I[Technician Workspace]

    G --> J[User Routes]
    G --> K[Asset Routes]
    G --> L[Ticket Routes]
    G --> M[Dashboard Routes]

    H --> N[Workspace Routes]
    I --> N

    D --> O[Authentication Model]
    D --> P[Login Limiter]

    J --> Q[User Model]
    K --> R[Asset Model]
    L --> S[Ticket Model]
    M --> T[Dashboard Model]
    N --> U[Workspace Model]

    O --> V[SQLite Database]
    P --> V
    Q --> V
    R --> V
    S --> V
    T --> V
    U --> V
```

## Authentication Workflow

```mermaid
flowchart TD
    A[Open Application] --> B{Valid Session}
    B -->|No| C[Login Page]
    C --> D[Enter Email and Password]
    D --> E[Validate CSRF Token]
    E --> F[Check Login Attempt Limit]
    F --> G[Verify Password Hash]
    G --> H{Valid Credentials}
    H -->|No| C
    H -->|Yes| I[Create Authenticated Session]
    I --> J[Determine User Role]

    B -->|Yes| J

    J -->|Admin| K[Administrator Dashboard]
    J -->|Employee| L[Employee Workspace]
    J -->|Technician| M[Technician Workspace]

    K --> N[Logout]
    L --> N
    M --> N

    N --> O[Clear Session]
    O --> C
```

## Role Permissions

| Functionality | Admin | Technician | Employee |
|---|:---:|:---:|:---:|
| Login and logout | Yes | Yes | Yes |
| Full system dashboard | Yes | No | No |
| Personal workspace | No | Yes | Yes |
| Manage users | Yes | No | No |
| Configure user passwords | Yes | No | No |
| Manage all assets | Yes | No | No |
| View assigned personal assets | Yes | Yes | Yes |
| Create support tickets | Yes | Yes | Yes |
| View all tickets | Yes | No | No |
| View personally submitted tickets | Yes | Yes | Yes |
| View tickets assigned to them | Yes | Yes | No |
| Assign technicians | Yes | No | No |
| Update assigned ticket status | Yes | Yes | No |
| Modify all ticket fields | Yes | No | No |
| Delete tickets | Yes | No | No |

Administrative permissions are subject to account protection
and database integrity rules.

## Project Structure

```text
IT-Asset-Ticket-Tracker/
|
|-- app.py
|-- requirements.txt
|-- seed_demo.py
|-- setup_password.py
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
|   |-- dashboard.py
|   |-- auth.py
|   |-- workspace.py
|   `-- login_limiter.py
|
|-- routes/
|   |-- user_routes.py
|   |-- asset_routes.py
|   |-- ticket_routes.py
|   |-- dashboard_routes.py
|   |-- auth_routes.py
|   `-- workspace_routes.py
|
|-- templates/
|   |-- navbar.html
|   |-- dashboard.html
|   |-- users.html
|   |-- assets.html
|   |-- tickets.html
|   |-- login.html
|   `-- workspace.html
|
|-- static/
|   |-- css/
|   |   |-- dashboard.css
|   |   |-- navbar.css
|   |   |-- login.css
|   |   `-- workspace.css
|   |
|   `-- js/
|       |-- common.js
|       |-- dashboard.js
|       |-- users.js
|       |-- assets.js
|       |-- tickets.js
|       `-- workspace.js
|
`-- tests/
    |-- test_app.py
    |-- test_auth.py
    |-- test_rbac.py
    `-- test_security.py
```

## Database Design

The application uses a relational SQLite database.

| Table | Purpose |
|---|---|
| users | Stores employee, technician and administrator records |
| assets | Stores IT equipment and assignment information |
| tickets | Stores technical support requests |
| maintenance | Reserved for future maintenance management |
| user_credentials | Stores password hashes and session versions |
| login_attempts | Stores login attempts for rate limiting |

### Entity Relationship Diagram

```mermaid
erDiagram
    USERS o|--o{ ASSETS : assigned_to
    USERS ||--o{ TICKETS : reports
    USERS o|--o{ TICKETS : handles
    ASSETS o|--o{ TICKETS : associated_with
    ASSETS ||--o{ MAINTENANCE : receives
    TICKETS o|--o{ MAINTENANCE : references
    USERS ||--o| USER_CREDENTIALS : authenticates_with

    USERS {
        integer user_id PK
        string name
        string email UK
        string department
        string role
        datetime created_at
    }

    ASSETS {
        integer asset_id PK
        string asset_tag UK
        string asset_type
        string brand
        string model
        string serial_number UK
        string status
        date purchase_date
        integer assigned_user_id FK
        datetime created_at
    }

    TICKETS {
        integer ticket_id PK
        string title
        string description
        string priority
        string status
        integer user_id FK
        integer asset_id FK
        integer technician_id FK
        datetime created_at
        datetime updated_at
    }

    USER_CREDENTIALS {
        integer user_id PK, FK
        string password_hash
        integer session_version
        datetime password_updated_at
    }

    LOGIN_ATTEMPTS {
        integer attempt_id PK
        string email
        string ip_address
        integer attempted_at
    }
```

The login_attempts table is independent of the users table
because unsuccessful login attempts may contain email
addresses that do not correspond to existing accounts.

### Credential Storage

Authentication credentials are stored separately from
general user information.

Passwords are never stored as plaintext.

The user_credentials table contains password hashes and
session versions. Session versions are used to invalidate
existing sessions when passwords are changed.

General user management API responses do not expose
password hashes.

## Installation and Setup

### Prerequisites

- Python 3.10 or newer, compatible with the pinned dependencies
- Git
- A modern web browser
- pip package manager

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

Verify installed dependencies:

```bash
python -m pip check
```

### 5. Initialize the database

```bash
python database/database.py
```

The SQLite database is created locally.

Existing database records are preserved during
database initialization.

### 6. Generate demonstration data

```bash
python seed_demo.py
```

This command populates the database with demonstration
users, assets and support tickets.

For a fresh demonstration installation, this also creates
administrator accounts required for the next step.

### 7. Configure the initial administrator password

```bash
python setup_password.py
```

Enter the following administrator email:

```text
demo.admin1@example.com
```

Enter and confirm a password containing between 12 and
128 characters.

Password input is hidden in the terminal.

No default plaintext login passwords are included
in the repository.

### 8. Run the application

```bash
python app.py
```

### 9. Open the application

Visit:

http://127.0.0.1:5000/

Sign in using the administrator email and password
configured in the previous step.

## Demonstration Data

To populate the application with realistic sample data:

```bash
python seed_demo.py
```

The demonstration script generates:

| Record Type | Quantity |
|---|---:|
| Employees | 10 |
| Technicians | 4 |
| Administrators | 2 |
| IT Assets | 30 |
| Support Tickets | 40 |
| Total Records | 86 |

The dataset includes:

- Multiple organizational departments.
- Different IT equipment types.
- Asset assignments.
- Different asset statuses.
- Realistic technical support issues.
- Multiple ticket priorities.
- Different ticket lifecycle stages.
- Technician assignments.

Existing records are preserved.

Repeated execution avoids duplicate demonstration records
using identifiable demonstration record keys.

The generated SQLite database remains local and is excluded
from version control.

## Demonstration Accounts

The demonstration dataset includes the following accounts:

| Role | Email |
|---|---|
| Administrator | demo.admin1@example.com |
| Backup Administrator | demo.admin2@example.com |
| Employee | demo.employee1@example.com |
| Technician | demo.technician1@example.com |

Passwords must be configured before these accounts
can be used to sign in.

Use the password setup utility:

```bash
python setup_password.py
```

Alternatively, an authenticated administrator can configure
other users' passwords using the Set Password action on the
Users page.

It is recommended to configure a backup administrator
account for local account recovery.

## Password Management

Administrators can configure passwords for existing users
through the application.

1. Sign in as an administrator.
2. Open the Users page.
3. Locate the required user.
4. Click Set Password.
5. Enter the administrator's current password.
6. Enter and confirm the new user password.
7. Save the password.

Passwords must contain between 12 and 128 characters.

When a password is changed, previously issued sessions
for that user are invalidated.

Administrators changing their own password are redirected
to the login page.

The setup_password.py utility remains available for initial
configuration and local account recovery.

## Application Pages

| Page | URL | Access |
|---|---|---|
| Login | /login | Public |
| Home | / | Authenticated users |
| Dashboard | /dashboard | Admin |
| User Management | /users-page | Admin |
| Asset Management | /assets-page | Admin |
| Ticket Management | /tickets-page | Admin |
| Personal Workspace | /workspace | Employee, Technician |

The home route automatically redirects authenticated users
to their appropriate workspace.

Unauthenticated users attempting to access protected
webpages are redirected to the login page.

## REST API

Administrative endpoints require administrator
authentication.

Personal workspace endpoints require Employee or
Technician authentication.

State-changing requests require a valid CSRF token.

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| GET | /login | Display login page |
| POST | /login | Authenticate user |
| POST | /logout | End authenticated session |
| GET | /api/auth/me | Retrieve current account information |
| PUT | /api/auth/users/{id}/password | Configure user password as administrator |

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
| GET | /api/dashboard | Retrieve system-wide dashboard statistics |

### Personal Workspace

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/workspace/assets | Retrieve personally assigned assets |
| GET | /api/workspace/tickets | Retrieve permitted personal and assigned tickets |
| POST | /api/workspace/tickets | Submit a personal support ticket |
| PATCH | /api/workspace/tickets/{id}/status | Update an assigned ticket status as technician |

### HTTP Response Codes

| Status Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 302 | Redirect |
| 400 | Invalid request or CSRF token |
| 401 | Authentication required or invalid credentials |
| 403 | Insufficient permissions |
| 404 | Resource not found |
| 409 | Duplicate record or data conflict |
| 413 | Request exceeds allowed size |
| 429 | Login or verification attempt limit exceeded |
| 500 | Internal server or database error |
| 503 | Database temporarily unavailable |

## Ticket Workflow

The typical support ticket lifecycle is:

```mermaid
flowchart LR
    A[Open] --> B[Assigned]
    B --> C[In Progress]
    C --> D[Resolved]
    D --> E[Closed]
```

### Employee Responsibilities

- Submit a technical support ticket.
- Select the ticket priority.
- Associate an assigned asset if required.
- Monitor ticket progress.

### Administrator Responsibilities

- Review submitted tickets.
- Assign technicians.
- Manage ticket details and priorities.
- Monitor ticket progress.
- Close completed tickets.

### Technician Responsibilities

- Review assigned support tickets.
- Start technical support work.
- Resolve assigned tickets.

Technician status transitions are restricted to:

```text
Assigned -> In Progress -> Resolved
```

Administrators retain broader ticket management capabilities,
subject to status validation and required technician
relationships.

When an assigned technician is deleted, active tickets
referencing that technician are automatically reopened.

## Asset Statuses

| Status | Description |
|---|---|
| Available | Asset is available for assignment |
| Assigned | Asset is assigned to a user |
| Under Repair | Asset requires repair or servicing |
| Retired | Asset is no longer in active service |

Assigned assets require an associated user.

Available and retired assets cannot remain assigned
to a user.

Assets under repair may retain their existing assignment.

## Ticket Priorities

| Priority | Description |
|---|---|
| Low | Minor issue with limited operational impact |
| Medium | Standard technical support request |
| High | Significant issue requiring prompt attention |
| Critical | Serious issue requiring urgent attention |

## User Roles

### Administrator

Manages users, passwords, assets, tickets and system-wide
operational statistics.

### Technician

Handles assigned support tickets, updates permitted ticket
statuses and accesses a personal workspace.

### Employee

Submits support tickets, monitors their progress and
views personally assigned IT assets.

## Security Implementation

### Password Hashing

Werkzeug password hashing protects stored credentials.

Passwords are verified using the corresponding password
hash verification functions.

### Session Management

Flask sessions maintain authenticated user identity.

Session configuration includes:

- HTTP-only cookies.
- SameSite Lax cookie protection.
- Eight-hour session lifetime.
- Session version validation.
- Session clearing during login and logout.

The current user role is retrieved from the database during
protected requests instead of trusting a role supplied
by the client.

### Secret Key Configuration

The application supports the SECRET_KEY environment variable.

If no secret key is configured, a random key is generated
for local development.

Restarting the application with a randomly generated key
invalidates previously issued sessions.

A persistent secret key should be configured for production
environments and must not be committed to version control.

### CSRF Protection

State-changing requests require a valid CSRF token.

The shared frontend JavaScript automatically includes
the token in same-origin protected API requests.

### Login Attempt Rate Limiting

The application implements database-backed rate limiting.

| Configuration | Value |
|---|---|
| Account and source IP limit | 5 attempts |
| Source IP-wide limit | 30 attempts |
| Attempt window | 15 minutes |
| Storage | SQLite |
| Limit exceeded response | HTTP 429 |

Successful authentication clears the corresponding
account and source IP attempt records.

Expired attempts are removed automatically during
subsequent rate-limit checks.

### Record-Level Authorization

Personal workspace queries restrict records according
to the authenticated user's identity.

Employees cannot access other employees' tickets or
personally assigned assets.

Technicians cannot update tickets assigned to other
technicians.

Restricted ticket updates cannot modify protected
ticket fields.

### Administrator Protection

The application prevents administrators from accidentally
deleting or demoting their own accounts.

Database-model checks also prevent removal of the final
administrator account with configured credentials.

### Security Response Headers

The application includes:

- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY
- Referrer-Policy: same-origin
- Cache-Control: no-store for non-static responses

These measures provide additional protection for local
application usage.

## Data Integrity

The application implements:

- Unique email constraints.
- Unique asset tag constraints.
- Unique asset serial number constraints.
- Foreign key relationships.
- Parameterized SQL queries.
- Transaction rollback.
- Database connection cleanup.
- Backend input validation.
- Relationship consistency during user deletion.
- Automatic asset release.
- Automatic ticket reopening.
- Technician role change protection.
- Administrator account protection.
- Credential deletion through foreign key cascades.
- Transaction-based ownership checks for personal
  ticket creation and technician status updates.

## Automated Testing

The application includes 97 automated test methods across
four test suites.

| Test Suite | Test Methods |
|---|---:|
| Core Application Regression | 40 |
| Authentication | 13 |
| Role-Based Access Control | 27 |
| Security and Session Handling | 17 |
| Total | 97 |

### Core Application Testing

- User CRUD operations.
- Asset CRUD operations.
- Ticket CRUD operations.
- Input validation.
- Duplicate record prevention.
- Database transaction rollback.
- Database locking regression.
- Foreign key relationship consistency.
- Dashboard statistics.
- Webpage accessibility.

### Authentication Testing

- Login page accessibility.
- Valid and invalid credentials.
- Unauthenticated API restrictions.
- Password hash storage.
- Credential exposure prevention.
- Session information.
- Login CSRF protection.
- Logout.
- Session invalidation following password changes.

### Role-Based Access Control Testing

- Administrator permissions.
- Employee permissions.
- Technician permissions.
- Role-specific workspace access.
- Administrative API restrictions.
- Record ownership protection.
- Unauthorized ticket assignment prevention.
- Technician status transition validation.
- CSRF protection.

### Security Testing

- Last administrator protection.
- Administrator password management.
- Incorrect administrator password rejection.
- Unauthorized password reset prevention.
- Password length validation.
- Session invalidation.
- Login attempt rate limiting.
- Expired attempt cleanup.
- Source IP-wide rate limiting.
- Security response headers.
- Logout without a valid session.

### Run All Tests

```bash
python -m unittest discover -s tests -v
```

### Run Core Application Tests

```bash
python -m unittest discover -s tests -p "test_app.py" -v
```

### Run Authentication Tests

```bash
python -m unittest discover -s tests -p "test_auth.py" -v
```

### Run RBAC Tests

```bash
python -m unittest discover -s tests -p "test_rbac.py" -v
```

### Run Security Tests

```bash
python -m unittest discover -s tests -p "test_security.py" -v
```

### Verify Python Syntax

```bash
python -m compileall app.py models routes database tests
```

Each test uses an isolated temporary SQLite database.

Existing application records are not modified during
automated testing.

The test suite verifies backend functionality, database
operations, authorization rules and HTTP responses.

Browser-based JavaScript interactions and visual layouts
require separate verification.

## Troubleshooting

### Database Initialization

If required database tables are missing, execute:

```bash
python database/database.py
```

This initializes the schema without deleting existing records.

### Unable to Sign In

Ensure that the user exists and has a configured password.

Use:

```bash
python setup_password.py
```

Verify the email address and configure a password if needed.

### Too Many Login Attempts

The application temporarily restricts login attempts
when the configured rate limit is exceeded.

Wait until the relevant attempts expire before trying again.

### Expired Session

Sign in again when a session expires or becomes invalid.

Restarting the application without a persistent secret key
also invalidates previous sessions.

### Missing Dependencies

Install dependencies again using:

```bash
python -m pip install -r requirements.txt
```

Verify package consistency:

```bash
python -m pip check
```

## Current Scope and Limitations

The project is designed for local development,
academic demonstration and portfolio use.

- Authentication and role-based authorization are implemented.
- Maintenance management is represented in the database
  schema but does not have a dedicated management interface.
- SQLite is used for local data storage.
- The Flask development server is not intended for public
  production deployment.
- HTTPS configuration is required for secure public deployment.
- Password recovery currently requires administrator
  assistance or the local password setup utility.
- Automated tests do not cover all browser interactions.
- A comprehensive production security review has not
  been performed.

## Future Enhancements

- Dedicated maintenance management.
- Email notifications for ticket updates.
- Password recovery through verified email.
- User-controlled password changes.
- Multi-factor authentication.
- Audit logs for administrative operations.
- Asset lifecycle history.
- Scheduled preventive maintenance.
- Service Level Agreement tracking.
- CSV and PDF report exports.
- Advanced dashboard analytics.
- Docker containerization.
- Deployment using a production WSGI server.
- HTTPS and production security configuration.

## Version Control

The project uses Git for version control and GitHub
for remote repository management.

Database files, virtual environments, environment secrets,
Python cache files and temporary development files are
excluded from version control.

Authentication and role-based access control were
developed on a separate feature branch and merged into
the main branch after development and testing.

## Author

Developed by **Srujan H V**.

GitHub Profile:
https://github.com/SRUJAN-H-V

Project Repository:
https://github.com/SRUJAN-H-V/IT-Asset-Ticket-Tracker

## Project Status

Core application development is complete within the
current project scope.

Implemented capabilities include user management, asset
management, ticket management, operational analytics,
authentication, role-based access control, personalized
workspaces and automated backend testing.

Dedicated maintenance management and production deployment
are reserved for future development.
