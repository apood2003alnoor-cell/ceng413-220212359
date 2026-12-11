def calculate_test_status(step_statuses):
    statuses = list(step_statuses)

    if "failed" in statuses:
        return "failed"

    if statuses and all(s == "passed" for s in statuses):
        return "passed"

    return "waiting"


def calculate_requirement_status(test_statuses):
    statuses = list(test_statuses)

    if "failed" in statuses:
        return "failed"

    if statuses and all(s == "passed" for s in statuses):
        return "verified"

    return "waiting"


def calculate_progress(test_statuses):
    statuses = list(test_statuses)

    if not statuses:
        return 0

    passed = statuses.count("passed")

    return round(passed / len(statuses) * 100, 2)