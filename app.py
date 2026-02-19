from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)
DB_FILE = "analytics.db"


def query_db(query, params=()):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def build_filter_query(legal_entities, partner_entities):
    conditions = []
    params = []

    if legal_entities:
        placeholders = ",".join(["?" for _ in legal_entities])
        conditions.append(f"legal_entity IN ({placeholders})")
        params.extend(legal_entities)

    if partner_entities:
        placeholders = ",".join(["?" for _ in partner_entities])
        conditions.append(f"partner_entity IN ({placeholders})")
        params.extend(partner_entities)

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    return where, params


@app.route("/")
def index():
    legal_entities = [
        r["legal_entity"]
        for r in query_db(
            "SELECT DISTINCT legal_entity FROM transactions ORDER BY legal_entity"
        )
    ]
    partner_entities = [
        r["partner_entity"]
        for r in query_db(
            "SELECT DISTINCT partner_entity FROM transactions ORDER BY partner_entity"
        )
    ]
    return render_template(
        "dashboard.html",
        legal_entities=legal_entities,
        partner_entities=partner_entities,
    )


@app.route("/api/partners")
def get_partners():
    selected_legal = request.args.getlist("legal_entities")
    if selected_legal:
        placeholders = ",".join(["?" for _ in selected_legal])
        rows = query_db(
            f"SELECT DISTINCT partner_entity FROM transactions WHERE legal_entity IN ({placeholders}) ORDER BY partner_entity",
            tuple(selected_legal),
        )
    else:
        rows = query_db(
            "SELECT DISTINCT partner_entity FROM transactions ORDER BY partner_entity"
        )
    return jsonify([r["partner_entity"] for r in rows])


@app.route("/api/data")
def get_data():
    legal_entities = request.args.getlist("legal_entities")
    partner_entities = request.args.getlist("partner_entities")

    where, params = build_filter_query(legal_entities, partner_entities)

    
    metrics_row = query_db(
        f"SELECT COUNT(*) as total_records, SUM(sales_amount) as total_sales, AVG(sales_amount) as avg_sales, SUM(quantity) as total_quantity FROM transactions {where}",
        params,
    )
    metrics = metrics_row[0] if metrics_row else {}

    
    sales_by_entity = query_db(
        f"SELECT legal_entity, SUM(sales_amount) as total FROM transactions {where} GROUP BY legal_entity ORDER BY total DESC",
        params,
    )

    count_by_partner = query_db(
        f"SELECT partner_entity, COUNT(*) as count FROM transactions {where} GROUP BY partner_entity ORDER BY count DESC",
        params,
    )

    sales_over_time = query_db(
        f"SELECT transaction_date, SUM(sales_amount) as total FROM transactions {where} GROUP BY transaction_date ORDER BY transaction_date",
        params,
    )

    qty_by_region = query_db(
        f"SELECT region, SUM(quantity) as total FROM transactions {where} GROUP BY region ORDER BY total ASC",
        params,
    )

    top_partners = query_db(
        f"SELECT partner_entity, SUM(sales_amount) as total FROM transactions {where} GROUP BY partner_entity ORDER BY total DESC LIMIT 10",
        params,
    )

    records = query_db(
        f"SELECT * FROM transactions {where} ORDER BY transaction_date",
        params,
    )

    return jsonify(
        {
            "metrics": metrics,
            "sales_by_entity": sales_by_entity,
            "count_by_partner": count_by_partner,
            "sales_over_time": sales_over_time,
            "qty_by_region": qty_by_region,
            "top_partners": top_partners,
            "records": records,
        }
    )


if __name__ == "__main__":
    app.run(debug=True)