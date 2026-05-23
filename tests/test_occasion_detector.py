import json
from datetime import datetime
from src.models import CustomerEvent, OrderEventData, ProfileUpdateEventData
from src.occasion_detector import run_occasion_detection

def test_occasion_detector_logic(tmp_path, monkeypatch):

    mock_events = [

        {
            "event_id": "1",
            "customer_id": "CUST-001",
            "event_type": "profile_update",
            "timestamp": "2025-05-10T12:00:00+00:00",
            "data": {
                "field": "birthday",
                "value": "1990-06-10",
                "recipient_name": None
            }
        },

        {
            "event_id": "2",
            "customer_id": "CUST-002",
            "event_type": "order",
            "timestamp": "2025-06-07T14:30:00+00:00",
            "data": {
                "order_id": "ORD-123456",
                "line_items": [{"sku": "ZUV-FLOW-001", "name": "Roses", "price": 250.0, "category": "flowers"}],
                "occasion_tag": "eid",
                "recipient_name": "Family",
                "recipient_relationship": "sibling",
                "total_aed": 250.0,
                "delivery_area": "Dubai"
            }
        },

        {
            "event_id": "3",
            "customer_id": "CUST-003",
            "event_type": "order",
            "timestamp": "2025-06-15T18:00:00+00:00",
            "data": {
                "order_id": "ORD-999999",
                "line_items": [{"sku": "ZUV-HAM-002", "name": "Hamper", "price": 450.0, "category": "hampers"}],
                "occasion_tag": "anniversary",
                "recipient_name": "Sarah",
                "recipient_relationship": "spouse",
                "total_aed": 450.0,
                "delivery_area": "Dubai"
            }
        },

        {
            "event_id": "4",
            "customer_id": "CUST-003",
            "event_type": "order",
            "timestamp": "2025-08-20T10:00:00+00:00",
            "data": {
                "order_id": "ORD-888888",
                "line_items": [{"sku": "ZUV-CHO-001", "name": "Chocolates", "price": 150.0, "category": "chocolates"}],
                "occasion_tag": "birthday",
                "recipient_name": "Sarah",
                "recipient_relationship": "spouse",
                "total_aed": 150.0,
                "delivery_area": "Dubai"
            }
        }
    ]

    mock_catalog = [
        {
            "sku": "ZUV-FLOW-001",
            "name": "Roses",
            "category": "flowers",
            "price_aed": 250.0,
            "occasion_tags": ["birthday", "anniversary", "eid"],
            "cultural_flags": {"alcohol_free": True, "halal": True, "vegan": True},
            "available": True
        },
        {
            "sku": "ZUV-HAM-002",
            "name": "Hamper",
            "category": "hampers",
            "price_aed": 450.0,
            "occasion_tags": ["anniversary"],
            "cultural_flags": {"alcohol_free": True, "halal": True, "vegan": True},
            "available": True
        }
    ]

    events_file = tmp_path / "synthetic_events.json"
    catalog_file = tmp_path / "product_catalogue.json"
    results_file = tmp_path / "occasion_detection_results.json"

    events_file.write_text(json.dumps(mock_events))
    catalog_file.write_text(json.dumps(mock_catalog))

    monkeypatch.setattr("src.occasion_detector.SYNTHETIC_EVENTS_FILE", events_file)
    monkeypatch.setattr("src.occasion_detector.PRODUCT_CATALOGUE_FILE", catalog_file)
    monkeypatch.setattr("src.occasion_detector.OCCASION_DETECTION_FILE", results_file)

    results = run_occasion_detection()

    c1_res = [r for r in results if r["customer_id"] == "CUST-001"]
    assert len(c1_res) == 1
    assert c1_res[0]["occasion"] == "birthday"
    assert c1_res[0]["predicted_date"] == "2026-06-10"
    assert c1_res[0]["confidence"] == "high"
    assert c1_res[0]["calendar_type"] == "gregorian"

    c2_res = [r for r in results if r["customer_id"] == "CUST-002"]
    assert len(c2_res) == 1
    assert c2_res[0]["occasion"] == "eid"
    assert c2_res[0]["predicted_date"] == "2026-05-27"
    assert c2_res[0]["calendar_type"] == "hijri"

    c3_res = [r for r in results if r["customer_id"] == "CUST-003"]

    assert len(c3_res) == 1
    assert c3_res[0]["occasion"] == "anniversary"
    assert c3_res[0]["predicted_date"] == "2026-06-15"
    assert c3_res[0]["confidence"] == "low"
    assert c3_res[0]["recipient_name"] == "Sarah"
    assert c3_res[0]["recipient_relationship"] == "spouse"
