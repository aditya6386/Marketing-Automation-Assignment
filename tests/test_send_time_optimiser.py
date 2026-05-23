import pytz
from datetime import datetime
from src.models import CustomerEvent
from src.send_time_optimiser import calculate_optimal_time, get_customer_timezone, get_segment_default_hour

def test_sto_quiet_hours_and_timezones():

    mock_events = [
        CustomerEvent(
            event_id="e1", customer_id="CUST-001", event_type="browse",
            timestamp="2025-05-10T18:00:00+00:00",
            data={"page_url": "url", "product_sku": "sku", "category": "flowers", "time_spent_seconds": 60.0}
        )
    ]

    tz = get_customer_timezone(mock_events)
    assert tz == "Asia/Dubai"

    opt_time_wa = calculate_optimal_time("CUST-001", "whatsapp", "2026-06-10", mock_events)
    assert opt_time_wa.astimezone(pytz.timezone("Asia/Dubai")).hour == 10

    opt_time_email = calculate_optimal_time("CUST-001", "email", "2026-06-10", mock_events)
    assert opt_time_email.astimezone(pytz.timezone("Asia/Dubai")).hour == 20

    assert opt_time_wa.hour != opt_time_email.hour

def test_sto_urgency_adjustment():

    mock_events = [
        CustomerEvent(
            event_id="e1", customer_id="CUST-001", event_type="browse",
            timestamp="2025-05-10T18:00:00+00:00", data={"page_url": "url", "product_sku": "sku", "category": "flowers", "time_spent_seconds": 60.0}
        ),
        CustomerEvent(
            event_id="e2", customer_id="CUST-001", event_type="browse",
            timestamp="2025-05-11T18:00:00+00:00", data={"page_url": "url", "product_sku": "sku", "category": "flowers", "time_spent_seconds": 60.0}
        ),
        CustomerEvent(
            event_id="e3", customer_id="CUST-001", event_type="browse",
            timestamp="2025-05-12T18:00:00+00:00", data={"page_url": "url", "product_sku": "sku", "category": "flowers", "time_spent_seconds": 60.0}
        )
    ]

    opt_time_urgent = calculate_optimal_time("CUST-001", "email", "2026-05-27", mock_events)
    local_hour = opt_time_urgent.astimezone(pytz.timezone("Asia/Dubai")).hour
    local_minute = opt_time_urgent.astimezone(pytz.timezone("Asia/Dubai")).minute

    assert local_hour == 8
    assert local_minute == 30

def test_sto_quiet_hours_avoidance():

    mock_events = [

        CustomerEvent(
            event_id="e1", customer_id="CUST-001", event_type="browse",
            timestamp="2025-05-10T19:30:00+00:00", data={"page_url": "url", "product_sku": "sku", "category": "flowers", "time_spent_seconds": 60.0}
        ),
        CustomerEvent(
            event_id="e2", customer_id="CUST-001", event_type="browse",
            timestamp="2025-05-11T19:30:00+00:00", data={"page_url": "url", "product_sku": "sku", "category": "flowers", "time_spent_seconds": 60.0}
        ),
        CustomerEvent(
            event_id="e3", customer_id="CUST-001", event_type="browse",
            timestamp="2025-05-12T19:30:00+00:00", data={"page_url": "url", "product_sku": "sku", "category": "flowers", "time_spent_seconds": 60.0}
        )
    ]

    opt_time = calculate_optimal_time("CUST-001", "email", "2026-06-15", mock_events)
    local_hour = opt_time.astimezone(pytz.timezone("Asia/Dubai")).hour

    assert local_hour == 9
