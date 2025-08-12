def validate_loan_request(data):
    required_fields = ['age', 'income', 'loan_amount']

    missing = [field for field in required_fields if field not in data]
    if missing:
        return False, f"Missing required fields: {', '.join(missing)}"

    if not isinstance(data['age'], int):
        return False, "Age must be an integer"

    if not isinstance(data['income'], int):
        return False, "Income must be an integer"

    if not isinstance(data['loan_amount'], int):
        return False, "Loan amount must be an integer"

    return True, None
