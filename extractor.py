import re
from difflib import SequenceMatcher

# -------------------------------
# Split lines
# -------------------------------
def split_lines(text):
    lines = re.split(r'\n|\.', text.lower())
    return [l.strip() for l in lines if len(l.strip()) > 3]


# -------------------------------
# Clean & generate key
# -------------------------------
def generate_key(line):
    # remove numbers
    line = re.sub(r'\d+', '', line)

    # remove symbols
    line = re.sub(r'[^a-zA-Z\s]', '', line)

    words = line.strip().split()

    stopwords = [
        "minimum", "required", "should", "must",
        "have", "valid", "at", "least", "of", "the",
        "and", "for", "with", "is", "are", "to"
    ]

    words = [w for w in words if w not in stopwords]

    key = "_".join(words[:3])

    return key.strip("_")


# -------------------------------
# Extract criteria from tender
# -------------------------------
def extract_criteria(text):
    lines = split_lines(text)

    criteria = []

    for line in lines:

        # ❌ Skip junk / headings
        if any(skip in line for skip in [
            "government tender",
            "eligibility criteria",
            "scope of work",
            "introduction",
            "table of contents",
            "annexure",
            "page"
        ]):
            continue

        if len(line.split()) < 3:
            continue

        key = generate_key(line)

        num_match = re.search(r'(\d+)', line)

        if num_match:
            value = int(num_match.group(1))
            ctype = "numeric"
        else:
            value = line
            ctype = "boolean"

        criteria.append({
            "name": key,
            "original": line,
            "type": ctype,
            "value": value
        })

    return criteria


# -------------------------------
# Extract bidder lines
# -------------------------------
def extract_bidder_info(text):
    return split_lines(text)


# -------------------------------
# Similarity matching
# -------------------------------
def similarity(a, b):
    return SequenceMatcher(None, a, b).ratio()


# -------------------------------
# Find best match in bidder
# -------------------------------
def find_best_match(criterion, bidder_lines):
    best_score = 0
    best_line = None

    for line in bidder_lines:
        score = similarity(criterion, line)

        if score > best_score:
            best_score = score
            best_line = line

    return best_line, best_score


# -------------------------------
# Evaluation
# -------------------------------
def evaluate(criteria, bidder_lines):
    results = []

    for rule in criteria:
        name = rule["name"]
        original = rule["original"]
        expected = rule["value"]
        ctype = rule["type"]

        matched_line, score = find_best_match(original, bidder_lines)

        if matched_line is None or score < 0.35:
            results.append({
                "criterion": name.replace("_", " ").title(),
                "expected": expected,
                "actual": None,
                "status": "Review",
                "reason": "No similar content found",
                "confidence": int(score * 100)
            })
            continue

        # Numeric comparison
        if ctype == "numeric":
            num_match = re.search(r'(\d+)', matched_line)

            if num_match:
                actual = int(num_match.group(1))

                if actual >= expected:
                    status = "Pass"
                    reason = f"{actual} >= {expected}"
                else:
                    status = "Fail"
                    reason = f"{actual} < {expected}"
            else:
                actual = None
                status = "Review"
                reason = "Number not found"

        # Boolean comparison
        else:
            actual = True
            status = "Pass"
            reason = "Matching statement found"

        results.append({
            "criterion": name.replace("_", " ").title(),
            "expected": expected,
            "actual": actual,
            "status": status,
            "reason": reason,
            "confidence": int(score * 100)
        })

    # Overall decision
    has_fail = any(r["status"] == "Fail" for r in results)
    has_review = any(r["status"] == "Review" for r in results)

    if has_fail:
        overall = "Not Eligible"
    elif has_review:
        overall = "Review"
    else:
        overall = "Eligible"

    return {
        "overall_status": overall,
        "details": results
    }