
import math
import json


# Overstrain limits for each product type
OSF_LIMITS = {
    "L": 11000,
    "M": 12000,
    "H": 13000
}


def diagnose_machine(reading):
    """
    Diagnose one machine reading using documented
    AI4I engineering conditions.

    This function does not use the original failure labels.
    It independently checks the sensor readings.
    """

    required_fields = [
        "Type",
        "Air temperature [K]",
        "Process temperature [K]",
        "Rotational speed [rpm]",
        "Torque [Nm]",
        "Tool wear [min]"
    ]

    # 1. Validate required fields
    for field in required_fields:

        if field not in reading:
            raise ValueError(f"Missing field: {field}")

        if reading[field] is None or str(reading[field]).strip() == "":
            raise ValueError(f"Empty value: {field}")

    # 2. Validate product type
    product_type = str(reading["Type"]).strip()

    if product_type not in OSF_LIMITS:
        raise ValueError("Product type must be L, M or H")

    # 3. Convert sensor values into numbers
    try:
        air_temp = float(reading["Air temperature [K]"])
        process_temp = float(reading["Process temperature [K]"])
        rpm = float(reading["Rotational speed [rpm]"])
        torque = float(reading["Torque [Nm]"])
        tool_wear = float(reading["Tool wear [min]"])

    except (ValueError, TypeError):
        raise ValueError("Sensor readings must be numeric")

    values = [
        air_temp,
        process_temp,
        rpm,
        torque,
        tool_wear
    ]

    # Reject infinite and NaN values
    if not all(math.isfinite(value) for value in values):
        raise ValueError("Sensor readings must be finite numbers")

    if any(value < 0 for value in values):
        raise ValueError("Sensor readings cannot be negative")

    causes = []
    possible_causes = []

    # ==================================================
    # 4. HEAT DISSIPATION FAILURE (HDF)
    # ==================================================

    temp_difference = process_temp - air_temp

    temperature_at_limit = math.isclose(
        temp_difference,
        8.6,
        rel_tol=0.0,
        abs_tol=1e-9
    )

    if (
        temp_difference < 8.6
        and not temperature_at_limit
        and rpm < 1380
    ):

        causes.append({
            "code": "HDF",
            "name": "Heat Dissipation Failure",
            "evidence": {
                "temperature_difference_k": round(
                    temp_difference, 4
                ),
                "temperature_limit_k": 8.6,
                "rotational_speed_rpm": rpm,
                "speed_limit_rpm": 1380,
                "condition": "Both limits crossed"
            }
        })

    # ==================================================
    # 5. POWER FAILURE (PWF)
    # ==================================================

    # Convert rotational speed from RPM to radians/second
    angular_speed = (2 * math.pi * rpm) / 60

    # Calculate power in watts
    power = torque * angular_speed

    lower_at_limit = math.isclose(
        power, 3500.0,
        rel_tol=0.0,
        abs_tol=1e-9
    )

    upper_at_limit = math.isclose(
        power, 9000.0,
        rel_tol=0.0,
        abs_tol=1e-9
    )

    below_minimum = power < 3500 and not lower_at_limit
    above_maximum = power > 9000 and not upper_at_limit

    if below_minimum or above_maximum:

        if below_minimum:
            crossed_limit = 3500
            condition = "Below minimum"

        else:
            crossed_limit = 9000
            condition = "Above maximum"

        causes.append({
            "code": "PWF",
            "name": "Power Failure",
            "evidence": {
                "calculated_power_w": round(power, 4),
                "crossed_limit_w": crossed_limit,
                "condition": condition,
                "normal_minimum_w": 3500,
                "normal_maximum_w": 9000
            }
        })

    # ==================================================
    # 6. OVERSTRAIN FAILURE (OSF)
    # ==================================================

    wear_load = tool_wear * torque

    osf_limit = OSF_LIMITS[product_type]

    wear_at_limit = math.isclose(
        wear_load,
        osf_limit,
        rel_tol=0.0,
        abs_tol=1e-9
    )

    if wear_load > osf_limit and not wear_at_limit:

        causes.append({
            "code": "OSF",
            "name": "Overstrain Failure",
            "evidence": {
                "product_type": product_type,
                "wear_load_minnm": round(wear_load, 4),
                "crossed_limit_minnm": osf_limit,
                "condition": "Above product-specific limit"
            }
        })

    # ==================================================
    # 7. TOOL WEAR FAILURE (TWF)
    # ==================================================

    # The actual trigger is randomly selected between
    # 200 and 240 minutes.
    #
    # A sensor reading alone cannot confirm whether the
    # tool was replaced or failed at its selected point.

    if 200 <= tool_wear <= 240:

        possible_causes.append({
            "code": "TWF",
            "name": "Possible Tool Wear Failure",
            "evidence": {
                "tool_wear_min": tool_wear,
                "documented_minimum_min": 200,
                "documented_maximum_min": 240
            },
            "note": (
                "Tool wear is within the documented range. "
                "The actual failure cannot be confirmed "
                "from this reading alone."
            )
        })

    # ==================================================
    # 8. FINAL DIAGNOSIS
    # ==================================================

    if causes:

        status = "evidence_found"

        message = (
            "One or more documented engineering "
            "conditions matched."
        )

    elif possible_causes:

        status = "possible_only"

        message = (
            "A possible failure indicator was found, "
            "but no deterministic failure condition "
            "was established."
        )

    else:

        status = "unknown"

        message = (
            "No documented deterministic failure "
            "condition was identified."
        )

    limitations = [
        "Random failure (RNF) cannot be inferred from sensor readings.",
        "Tool wear alone cannot confirm a TWF event."
    ]

    return {
        "status": status,
        "message": message,
        "causes": causes,
        "possible_causes": possible_causes,
        "limitations": limitations
    }


# ==================================================
# 9. DEMONSTRATION
# ==================================================

if __name__ == "__main__":

    example = {
        "Type": "L",
        "Air temperature [K]": 300,
        "Process temperature [K]": 308,
        "Rotational speed [rpm]": 1300,
        "Torque [Nm]": 50,
        "Tool wear [min]": 230
    }

    result = diagnose_machine(example)

    print("\n========== MACHINE DIAGNOSIS ==========")

    print(json.dumps(result, indent=4))

    print("\n========== ANALYSIS COMPLETED ==========")
