import json
from src.models import OccasionDetectionResult, CustomerEvent
from src.decision_engine import run_campaign_decision_engine, analyze_customer_engagement_and_consent

def test_decision_engine_consent_and_fatigue(tmp_path, monkeypatch):

    mock_events = [

        {
            "event_id": "e15-1", "customer_id": "CUST-015", "event_type": "whatsapp_interaction",
            "timestamp": "2025-10-15T12:00:00+00:00",
            "data": {"direction": "inbound", "template_name": None, "read": True, "opted_out": True}
        },

        {
            "event_id": "e1-1", "customer_id": "CUST-001", "event_type": "whatsapp_interaction",
            "timestamp": "2025-05-10T10:00:00+00:00",
            "data": {"direction": "outbound", "template_name": "marketing", "read": True, "opted_out": False}
        },
        {
            "event_id": "e1-2", "customer_id": "CUST-001", "event_type": "whatsapp_interaction",
            "timestamp": "2025-05-11T10:00:00+00:00",
            "data": {"direction": "outbound", "template_name": "marketing", "read": True, "opted_out": False}
        }
    ]

    mock_catalog = [
        {
            "sku": "ZUV-FLOW-001", "name": "Roses Premium", "category": "flowers", "price_aed": 250.0,
            "occasion_tags": ["birthday", "anniversary", "eid"],
            "cultural_flags": {"alcohol_free": True, "halal": True, "vegan": True}, "available": True
        }
    ]

    mock_detections = [

        {
            "customer_id": "CUST-015", "occasion": "eid", "predicted_date": "2026-05-27",
            "confidence": "high", "evidence": ["Explicit"], "recipient_name": "Mom", "recipient_relationship": "mother",
            "calendar_type": "hijri"
        },

        {
            "customer_id": "CUST-001", "occasion": "birthday", "predicted_date": "2026-06-10",
            "confidence": "high", "evidence": ["Explicit"], "recipient_name": None, "recipient_relationship": None,
            "calendar_type": "gregorian"
        },

        {
            "customer_id": "CUST-001", "occasion": "anniversary", "predicted_date": "2026-06-12",
            "confidence": "low", "evidence": ["Inferred"], "recipient_name": "Sarah", "recipient_relationship": "spouse",
            "calendar_type": "gregorian"
        }
    ]

    events_file = tmp_path / "synthetic_events.json"
    catalog_file = tmp_path / "product_catalogue.json"
    schedule_file = tmp_path / "campaign_schedule.json"

    events_file.write_text(json.dumps(mock_events))
    catalog_file.write_text(json.dumps(mock_catalog))

    monkeypatch.setattr("src.decision_engine.SYNTHETIC_EVENTS_FILE", events_file)
    monkeypatch.setattr("src.decision_engine.PRODUCT_CATALOGUE_FILE", catalog_file)
    monkeypatch.setattr("src.decision_engine.CAMPAIGN_SCHEDULE_FILE", schedule_file)

    schedule = run_campaign_decision_engine(mock_detections, mock_catalog)

    c15_sends = [s for s in schedule if s["customer_id"] == "CUST-015"]
    assert len(c15_sends) == 1

    assert c15_sends[0]["channel"] != "whatsapp"
    assert c15_sends[0]["consent_status"]["whatsapp"] is False

    assert c15_sends[0]["channel"] == "email"

    c1_sends = [s for s in schedule if s["customer_id"] == "CUST-001"]

    assert len(c1_sends) == 1
    assert c1_sends[0]["occasion"] == "birthday"

    assert c1_sends[0]["channel"] == "whatsapp"
