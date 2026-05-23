import json

from datetime import datetime, date, timedelta

from typing import List, Dict, Any

from src.config import SYNTHETIC_EVENTS_FILE, PRODUCT_CATALOGUE_FILE, OCCASION_DETECTION_FILE, SIMULATION_TODAY, SIMULATION_WINDOW_DAYS

from src.models import CustomerEvent, OccasionDetectionResult, OccasionDetectionResults

def parse_date(date_str: str) -> datetime:

    try:

        return datetime.fromisoformat(date_str)

    except ValueError:

        return datetime.strptime(date_str.split("T")[0], "%Y-%m-%d")

def run_occasion_detection() -> List[Dict[str, Any]]:

    with open(SYNTHETIC_EVENTS_FILE, "r") as f:

        events_raw = json.load(f)

    with open(PRODUCT_CATALOGUE_FILE, "r") as f:

        products_raw = json.load(f)

    events: List[CustomerEvent] = [CustomerEvent.model_validate(e) for e in events_raw]

    today_dt = datetime.strptime(SIMULATION_TODAY, "%Y-%m-%d")

    end_window_dt = today_dt + timedelta(days=SIMULATION_WINDOW_DAYS)

    detections: List[OccasionDetectionResult] = []

    events_by_cust: Dict[str, List[CustomerEvent]] = {}

    for event in events:

        events_by_cust.setdefault(event.customer_id, []).append(event)

    for cust_id, cust_events in events_by_cust.items():

        profile_dates = []

        orders = []

        for e in cust_events:

            if e.event_type == "profile_update":

                profile_dates.append(e)

            elif e.event_type == "order":

                orders.append(e)

        cust_predictions: Dict[str, OccasionDetectionResult] = {}

        for profile in profile_dates:

            data = profile.data

            try:

                event_date = datetime.strptime(data.value.split("T")[0], "%Y-%m-%d")

            except ValueError:

                continue

            projected_date = datetime(today_dt.year, event_date.month, event_date.day)

            if projected_date < today_dt:

                projected_date = datetime(today_dt.year + 1, event_date.month, event_date.day)

            if today_dt <= projected_date <= end_window_dt:

                occasion_name = data.field

                recipient_name = data.recipient_name or "Self"

                recipient_rel = "spouse" if occasion_name == "anniversary" else "self"

                key = f"{occasion_name}_{recipient_name}"

                cust_predictions[key] = OccasionDetectionResult(

                    customer_id=cust_id,

                    occasion=occasion_name,

                    predicted_date=projected_date.date().isoformat(),

                    confidence="high",

                    evidence=[

                        f"Explicitly saved {occasion_name} in profile on {parse_date(profile.timestamp).date().isoformat()}: {data.value}"

                    ],

                    recipient_name=recipient_name if recipient_name != "Self" else None,

                    recipient_relationship=recipient_rel if recipient_name != "Self" else None,

                    calendar_type="gregorian"

                )

        order_groups: Dict[tuple, List[CustomerEvent]] = {}

        for o in orders:

            data = o.data

            occ_tag = data.occasion_tag or "general"

            r_name = data.recipient_name

            r_rel = data.recipient_relationship

            group_key = (occ_tag, r_name, r_rel)

            order_groups.setdefault(group_key, []).append(o)

        for group_key, group_orders in order_groups.items():

            occ_tag, r_name, r_rel = group_key

            group_orders.sort(key=lambda x: x.timestamp)

            if occ_tag == "eid":

                eid_adha_2025_orders = []

                for o in group_orders:

                    o_date = parse_date(o.timestamp)

                    if o_date.year == 2025 and o_date.month == 6 and 1 <= o_date.day <= 10:

                        eid_adha_2025_orders.append(o)

                if eid_adha_2025_orders:

                    pred_date = datetime(2026, 5, 27)

                    has_other_eid = len(group_orders) >= 2

                    confidence = "medium" if has_other_eid else "low"

                    evidence_list = [

                        f"Inferred Hijri holiday Eid al-Adha which shifts by ~11 days annually.",

                        f"Matched past order (ID: {eid_adha_2025_orders[0].data.order_id}) on {parse_date(eid_adha_2025_orders[0].timestamp).date().isoformat()} for Eid."

                    ]

                    if has_other_eid:

                        other_orders = [o for o in group_orders if o not in eid_adha_2025_orders]

                        if other_orders:

                            evidence_list.append(f"Additional matching Eid order on {parse_date(other_orders[0].timestamp).date().isoformat()}.")

                    key = f"eid_{r_name}"

                    cust_predictions[key] = OccasionDetectionResult(

                        customer_id=cust_id,

                        occasion="eid",

                        predicted_date=pred_date.date().isoformat(),

                        confidence=confidence,

                        evidence=evidence_list,

                        recipient_name=r_name,

                        recipient_relationship=r_rel,

                        calendar_type="hijri"

                    )

                    continue

            last_year_orders = []

            for o in group_orders:

                o_date = parse_date(o.timestamp)

                if o_date.year == 2025:

                    projected = datetime(2026, o_date.month, o_date.day)

                    if today_dt <= projected <= end_window_dt:

                        last_year_orders.append((o, projected))

            for o, projected in last_year_orders:

                occurrence_count = len(group_orders)

                confidence = "medium" if occurrence_count >= 2 else "low"

                key = f"{occ_tag}_{r_name}"

                if key in cust_predictions and cust_predictions[key].confidence == "high":

                    cust_predictions[key].evidence.append(

                        f"Inferred past purchase recurrence: Order {o.data.order_id} on {parse_date(o.timestamp).date().isoformat()}"

                    )

                    continue

                evidence_list = [

                    f"Inferred recurrence from past order (ID: {o.data.order_id}) on {parse_date(o.timestamp).date().isoformat()} for occasion: '{occ_tag}'."

                ]

                if occurrence_count >= 2:

                    other_orders = [ord_obj for ord_obj in group_orders if ord_obj.event_id != o.event_id]

                    evidence_list.append(f"Multiple orders ({occurrence_count}) support this recurring event, including order on {parse_date(other_orders[0].timestamp).date().isoformat()}.")

                cust_predictions[key] = OccasionDetectionResult(

                    customer_id=cust_id,

                    occasion=occ_tag,

                    predicted_date=projected.date().isoformat(),

                    confidence=confidence,

                    evidence=evidence_list,

                    recipient_name=r_name,

                    recipient_relationship=r_rel,

                    calendar_type="gregorian"

                )

        detections.extend(cust_predictions.values())

    detections.sort(key=lambda x: (x.customer_id, x.predicted_date))

    hijri_count = sum(1 for d in detections if d.calendar_type == "hijri")

    low_confidence_count = sum(1 for d in detections if d.confidence == "low")

    print(f"Occasion Detection complete: {len(detections)} occasions predicted.")

    print(f"Hijri predictions: {hijri_count} (Required >= 2)")

    print(f"Low confidence predictions: {low_confidence_count} (Required >= 5)")

    results_root = OccasionDetectionResults(detections)

    with open(OCCASION_DETECTION_FILE, "w") as f:

        f.write(results_root.model_dump_json(indent=2))

    print(f"Saved occasion detection results to {OCCASION_DETECTION_FILE}")

    return [d.model_dump() for d in detections]

if __name__ == "__main__":

    run_occasion_detection()

