def evaluate_bidder(criteria, bidder_data):
    results = []

    for rule in criteria:
        name = rule.get("name")
        expected = rule.get("value")
        operator = rule.get("operator")
        ctype = rule.get("type")

        actual = bidder_data.get(name, None)

        # --- Decision logic ---
        if actual is None:
            status = "Review"
            reason = f"{name} not found in bidder documents"

        elif ctype == "numeric":
            if operator == ">=":
                if actual >= expected:
                    status = "Pass"
                    reason = f"{actual} >= {expected}"
                else:
                    status = "Fail"
                    reason = f"{actual} < {expected}"

        elif ctype == "boolean":
            if actual:
                status = "Pass"
                reason = "Requirement satisfied"
            else:
                status = "Fail"
                reason = "Requirement not satisfied"

        else:
            status = "Review"
            reason = "Unknown type"

        results.append({
            "criterion": name,
            "expected": expected,
            "actual": actual,
            "status": status,
            "reason": reason
        })

    # --- Final decision ---
    has_fail = any(r["status"] == "Fail" for r in results)
    has_review = any(r["status"] == "Review" for r in results)

    if has_fail:
        overall_status = "Not Eligible"
    elif has_review:
        overall_status = "Review"
    else:
        overall_status = "Eligible"

    return {
        "overall_status": overall_status,
        "details": results
    }