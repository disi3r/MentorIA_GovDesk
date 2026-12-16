# Integrations & Backend Connectivity

To file real requests, GovDesk must connect to the systems a municipality already runs.

## What exists today

One integration seam is implemented: the `TicketingBackend` protocol in [`src/govdesk/backends.py`](../src/govdesk/backends.py), with two methods (`create` and `get`). `LocalTicketing` is a mock that keeps tickets in memory or in a JSON file and is used by the demo and the tests. Connecting a real case-management system means implementing those two methods.

Everything below is the **planned** integration map. None of it is implemented yet.

## Planned Integration Points

### 1. Municipal Service Management Systems
*   **Function:** Creating and updating service requests.
*   **Integration Method:** REST/GraphQL APIs or Webhooks.
*   **Agent Action:** The AI gathers the necessary information from the citizen and constructs the structured payload required to open a ticket in systems like ServiceNow, Jira Service Management, or custom GovTech CRM solutions.

### 2. Case Management Platforms
*   **Function:** Tracking complex, multi-stage procedures (e.g., business licensing).
*   **Integration Method:** API integration with bidirectional syncing.
*   **Agent Action:** The AI can query the system using the citizen's case ID to provide real-time status updates and estimated completion times.

### 3. Government Digital Portals & ID Systems
*   **Function:** Authentication and user verification.
*   **Integration Method:** OAuth 2.0 / OpenID Connect with national or municipal digital identity providers.
*   **Agent Action:** Ensuring that sensitive administrative tasks are only executed once the citizen's identity has been cryptographically validated in the digital portal.

### 4. Scheduling APIs
*   **Function:** Booking in-person appointments at municipal offices.
*   **Integration Method:** CalDAV or specific platform APIs (e.g., Microsoft Bookings, Calendly).
*   **Agent Action:** Presenting available time slots to the citizen and confirming the booking directly within the chat interface.

---
**[⬅️ Back to Architecture Overview](overview.md)** | **[Return to README](../README.md)**
