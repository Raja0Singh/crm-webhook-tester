# HubSpot & Pipedrive CRM Dual Sync Board

A lightweight, single-file Python web application using `streamlit` that visualizes LinkedIn lead journeys and tests live HubSpot Contacts and Pipedrive Persons direct API integrations simultaneously.

## Features
- **Kanban Board UI**: Group prospects by status (`Scraped`, `Connection Sent`, `Replied`).
- **Simultaneous Direct Sync**: Pushes replied leads to HubSpot (Contacts API v3) and Pipedrive (Persons API) simultaneously.
- **Independent Try/Except**: Ensures a failure in HubSpot doesn't block Pipedrive syncing, and vice versa.
- **Transactions Logger**: A real-time debugger displaying full request/response payloads in expander panels for quick API diagnostics.
- **Sidebar Reset Controls**: Re-seed prospects and clear API logs instantly.

## Installation
Ensure you have Python 3.8+ installed. Install the necessary dependencies:

```bash
pip install streamlit requests
```

## Running the Application
To run the Streamlit dashboard:

```bash
streamlit run app.py --server.headless=true --browser.gatherUsageStats=false
```

Once running, navigate to `http://localhost:8501` in your browser.

## Security Warning
> [!IMPORTANT]
> The Private Access Tokens (PATs) and API tokens are hardcoded for quick prototyping in this repository. Ensure you migrate these keys to a secure `.env` file and use a library like `python-dotenv` before deploying or making this repository public.
