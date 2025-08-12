from flask import Flask, render_template, request, redirect
import requests
import os
from dotenv import load_dotenv

load_dotenv(".env.local")

app = Flask(__name__)

API_KEY = os.getenv("API_SECRET_KEY")
BACKEND_BASE = "http://localhost:5000"
HEADERS = {"X-API-KEY": API_KEY, "Content-Type": "application/json"}

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    if request.method == "POST":
        data = {
            "name": request.form["name"],
            "age": int(request.form["age"]),
            "income": int(request.form["income"]),
            "loan_amount": int(request.form["loan_amount"])
        }
        res = requests.post(f"{BACKEND_BASE}/check-loan-eligibility", json=data, headers=HEADERS)
        if res.status_code in (200, 400):
            result = res.json()
    return render_template("form.html", result=result)

@app.route("/admin")
def admin():
    # Get filters from query params
    name = request.args.get("name", "")
    from_date = request.args.get("from_date", "")
    to_date = request.args.get("to_date", "")

    # Build query string
    query_params = []
    if name:
        query_params.append(f"name={name}")
    if from_date:
        query_params.append(f"from_date={from_date}")
    if to_date:
        query_params.append(f"to_date={to_date}")

    query_string = "&".join(query_params)
    api_url = f"{BACKEND_BASE}/get-all-applications"
    if query_string:
        api_url += f"?{query_string}"

    res = requests.get(api_url, headers=HEADERS)
    applications = res.json() if res.status_code == 200 else []

    return render_template("admin.html", applications=applications, name=name, from_date=from_date, to_date=to_date)

@app.route("/export")
def export():
    return redirect(f"{BACKEND_BASE}/export-applications-csv", code=302)

if __name__ == "__main__":
    app.run(port=3000, debug=True)



from flask import render_template

@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_error(e):
    return render_template("500.html"), 500
