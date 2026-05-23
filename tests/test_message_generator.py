import json
from src.models import OccasionDetectionResult
from src.message_generator import generate_campaign_message, apply_content_safety_filter

def test_message_generator_and_safety_filters():
    mock_catalog = [
        {
            "sku": "ZUV-FLOW-001",
            "name": "Desert Rose Deluxe",
            "category": "flowers",
            "price_aed": 350.0,
            "occasion_tags": ["birthday", "anniversary", "eid"],
            "cultural_flags": {"alcohol_free": True, "halal": True, "vegan": True},
            "available": True
        },
        {
            "sku": "ZUV-HAM-005",
            "name": "Luxury Champagne Hamper",
            "category": "hampers",
            "price_aed": 950.0,
            "occasion_tags": ["anniversary"],
            "cultural_flags": {"alcohol_free": False, "halal": False, "vegan": False},
            "available": True
        }
    ]

    email_dirty = {
        "subject": "Exclusive Birthday Sale Just For You",
        "body": "Hi Alexander, enjoy a special 20% discount on our roses today."
    }

    email_clean = apply_content_safety_filter("email", email_dirty, mock_catalog, "birthday")
    assert "sale" not in email_clean["subject"].lower()
    assert "discount" not in email_clean["body"].lower()

    eid_dirty_wa = {
        "template_body": "Hello Fatima, celebrate Eid with our select premium wine hampers.",
        "variables": ["Fatima"],
        "has_opt_out_footer": True
    }

    wa_clean = apply_content_safety_filter("whatsapp", eid_dirty_wa, mock_catalog, "eid")
    assert "wine" not in wa_clean["template_body"].lower()
    assert "alcohol" not in wa_clean["template_body"].lower()

    wa_no_footer = {
        "template_body": "Dear Fatima, make your mom's day special with our handcrafted flowers.",
        "variables": ["Fatima"],
        "has_opt_out_footer": False
    }

    wa_clean_footer = apply_content_safety_filter("whatsapp", wa_no_footer, mock_catalog, "birthday")
    assert wa_clean_footer["has_opt_out_footer"] is True
    assert "STOP" in wa_clean_footer["template_body"]

    long_push = {
        "text": "A" * 200,
        "deep_link": "zuvees://products/ZUV-FLOW-001"
    }

    push_clean = apply_content_safety_filter("push", long_push, mock_catalog, "birthday")
    assert len(push_clean["text"]) <= 150
    assert push_clean["text"].endswith("...")
