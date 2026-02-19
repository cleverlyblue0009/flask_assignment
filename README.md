# Analytics Dashboard — Flask + SQLite

A fully working local analytics dashboard built with **Flask** and **SQLite**, featuring a dark-themed UI with interactive charts and reactive filtering.

## Features

- **Multi-select filters** for Legal Entity and Partner Entity
- **Dependent filtering** — Partner options update automatically based on selected Legal Entities
- **Reactive metrics** — Total records, total sales, average sales, and total quantity
- **5 interactive charts** — Bar, doughnut, line, and horizontal bar (powered by Chart.js)
- **Data table** — Full filtered dataset with colour-coded badges
- **Toggle analytics** — Show/hide the charts section on demand
- **No page reloads** — All filtering and updates happen via fetch API calls

## Project Structure

```
flask_dashboard/
├── app.py                  # Flask app and API routes
├── init_db.py              # Database setup and sample data
├── requirements.txt        # Python dependencies
└── templates/
    └── dashboard.html      # Jinja2 template (UI + Chart.js)
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Initialize the Database

Creates `analytics.db` with 50 sample transactions:

```bash
python init_db.py
```

### 3. Run the App

```bash
python app.py
```

Open your browser at **http://127.0.0.1:5000**

## How It Works

### Backend (`app.py`)

Flask exposes three routes:

| Route | Method | Description |
|---|---|---|
| `/` | GET | Renders the dashboard HTML via Jinja2 |
| `/api/partners` | GET | Returns partner entities filtered by selected legal entities |
| `/api/data` | GET | Returns metrics, chart data, and records as JSON |

All filtering is done at the SQL level — no pandas involved.

### Frontend (`dashboard.html`)

- Jinja2 renders the initial filter options server-side on page load
- JavaScript handles all interactivity: filter clicks trigger fetch calls to `/api/data` and `/api/partners`
- Charts are rendered using **Chart.js** (loaded from CDN — no extra install needed)
- All state (selected filters) is managed in plain JS `Set` objects

### Database (`analytics.db`)

Created automatically by `init_db.py`. Schema:

```
transactions
├── id               INTEGER  (primary key)
├── legal_entity     TEXT
├── partner_entity   TEXT
├── sales_amount     REAL
├── transaction_date TEXT
├── quantity         INTEGER
└── region           TEXT
```

## Usage

1. Use the **Legal Entity** tags to select one or more entities
2. Use the **Partner Entity** tags to further refine — options update automatically
3. View updated **metrics** at a glance
4. Click **Show Analytics** to reveal all 5 charts
5. Scroll down to browse the **full data table**

## Dependencies

| Package | Purpose |
|---|---|
| `flask` | Web framework and Jinja2 templating |
| `sqlite3` | Database (Python standard library, no install needed) |
| `chart.js` | Charts in the browser (loaded via CDN) |

## Differences from the Streamlit Version

| Streamlit | Flask |
|---|---|
| Python handles UI state | JS handles UI state |
| Matplotlib / Seaborn charts | Chart.js (browser-native) |
| Full page rerenders | Fetch API, no reloads |
| Single script | Separated backend + template |
| `pip install streamlit` | `pip install flask` only |
