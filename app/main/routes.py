from flask import request, jsonify
from app.main import main
from app.main.utils import check_loan_eligibility
from app.main.validators import validate_loan_request
from app.db import SessionLocal
from app.main.models import LoanApplication
import logging
from sqlalchemy.orm import joinedload
from app.main.auth import require_api_key

@main.route('/ping', methods=['GET'])
def ping():
    return jsonify({"message": "pong"}), 200


@main.route('/check-loan-eligibility', methods=['POST'])
@require_api_key
def check_eligibility():
    data = request.get_json()

    if not data:
        logging.warning("No input received in request")
        return jsonify({"error": "No input received"}), 400

    is_valid, error = validate_loan_request(data)
    if not is_valid:
        logging.warning(f"Validation failed: {error} | Data: {data}")
        return jsonify({"eligible": False, "reason": error}), 400

    result = check_loan_eligibility(data)

    # Log result to console and file
    logging.info(f"Loan check input: {data} → Result: {result}")

    # Save to database
    try:
        session = SessionLocal()
        loan_entry = LoanApplication(
            name=data.get("name"),
            age=data["age"],
            income=data["income"],
            loan_amount=data["loan_amount"],
            eligible=result["eligible"],
            approved_amount=result.get("approved_amount", 0),
            decision=result.get("reason") or result.get("message")
        )
        session.add(loan_entry)
        session.commit()
    except Exception as e:
        logging.error(f"Database insert failed: {e}")
        return jsonify({"error": "Internal server error"}), 500
    finally:
        session.close()

    return jsonify(result), 200




from datetime import datetime

@main.route('/get-all-applications', methods=['GET'])
@require_api_key
def get_all_applications():
    try:
        session = SessionLocal()

        # Read optional query params
        name_filter = request.args.get("name")
        from_date_str = request.args.get("from_date")
        to_date_str = request.args.get("to_date")

        query = session.query(LoanApplication)

        # Apply name filter
        if name_filter:
            query = query.filter(LoanApplication.name.ilike(f"%{name_filter}%"))

        # Apply date filters
        if from_date_str:
            from_date = datetime.strptime(from_date_str, "%Y-%m-%d")
            query = query.filter(LoanApplication.created_at >= from_date)

        if to_date_str:
            to_date = datetime.strptime(to_date_str, "%Y-%m-%d")
            query = query.filter(LoanApplication.created_at <= to_date)

        applications = query.all()

        result = []
        for app in applications:
            result.append({
                "id": app.id,
                "name": app.name,
                "age": app.age,
                "income": app.income,
                "loan_amount": app.loan_amount,
                "eligible": app.eligible,
                "approved_amount": app.approved_amount,
                "decision": app.decision,
                "created_at": app.created_at.strftime("%Y-%m-%d %H:%M:%S")
            })

        logging.info(f"Fetched {len(result)} filtered applications")
        return jsonify(result), 200

    except Exception as e:
        logging.error(f"Error fetching applications: {e}")
        return jsonify({"error": "Failed to fetch records"}), 500

    finally:
        session.close()



import csv
from flask import send_file
from io import BytesIO
from app.db import SessionLocal
from app.main.models import LoanApplication

from datetime import datetime

@main.route('/export-applications-csv', methods=['GET'])
@require_api_key
def export_applications_csv():
    try:
        session = SessionLocal()

        # Get filters from query params
        name_filter = request.args.get("name")
        from_date_str = request.args.get("from_date")
        to_date_str = request.args.get("to_date")

        query = session.query(LoanApplication)

        if name_filter:
            query = query.filter(LoanApplication.name.ilike(f"%{name_filter}%"))

        if from_date_str:
            from_date = datetime.strptime(from_date_str, "%Y-%m-%d")
            query = query.filter(LoanApplication.created_at >= from_date)

        if to_date_str:
            to_date = datetime.strptime(to_date_str, "%Y-%m-%d")
            query = query.filter(LoanApplication.created_at <= to_date)

        applications = query.all()

        # Write to CSV in memory
        from io import StringIO, BytesIO
        import csv

        string_io = StringIO()
        writer = csv.writer(string_io)

        writer.writerow([
            "ID", "Name", "Age", "Income", "Loan Amount",
            "Eligible", "Approved Amount", "Decision", "Created At"
        ])

        for app in applications:
            writer.writerow([
                app.id,
                app.name,
                app.age,
                app.income,
                app.loan_amount,
                app.eligible,
                app.approved_amount,
                app.decision,
                app.created_at.strftime("%Y-%m-%d %H:%M:%S")
            ])

        bytes_io = BytesIO()
        bytes_io.write(string_io.getvalue().encode('utf-8'))
        bytes_io.seek(0)

        logging.info(f"Exported {len(applications)} filtered applications to CSV")

        return send_file(
            bytes_io,
            mimetype='text/csv',
            as_attachment=True,
            download_name='filtered_loan_applications.csv'
        )

    except Exception as e:
        logging.error(f"CSV export failed: {e}")
        return jsonify({"error": "Failed to export CSV"}), 500

    finally:
        session.close()
