def check_loan_eligibility(data):
    age = data.get("age")
    income = data.get("income")
    loan_amount = data.get("loan_amount")

    # Step 1: Basic presence check
    if age is None or income is None or loan_amount is None:
        return {
            "eligible": False,
            "reason": "Missing required field(s): age, income, loan_amount"
        }

    # Step 2: Type check
    if not isinstance(age, int) or not isinstance(income, int) or not isinstance(loan_amount, int):
        return {
            "eligible": False,
            "reason": "All fields must be integers"
        }

    # Step 3: Business rules
    if age < 21 or age > 60:
        return {"eligible": False, "reason": "Age must be between 21 and 60"}

    if income < 15000:
        return {"eligible": False, "reason": "Income too low"}

    if loan_amount > income * 10:
        return {"eligible": False, "reason": "Loan exceeds 10x monthly income"}

    # Passed all checks
    return {
        "eligible": True,
        "approved_amount": loan_amount,
        "message": "Loan approved"
    }
