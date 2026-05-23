import json
from pathlib import Path
from src.config import PRODUCT_CATALOGUE_FILE, SYNTHETIC_EVENTS_FILE
from src.data_generator import generate_product_catalogue, generate_synthetic_events

def test_product_catalogue_generation():
    products = generate_product_catalogue()
    assert len(products) == 100

    categories = set(p["category"] for p in products)
    assert len(categories) == 6
    assert all(c in categories for c in ["flowers", "cakes", "chocolates", "hampers", "perfumes", "combos"])

    for p in products:
        assert "cultural_flags" in p
        assert "alcohol_free" in p["cultural_flags"]
        assert "halal" in p["cultural_flags"]
        assert "vegan" in p["cultural_flags"]
        assert "available" in p

def test_synthetic_events_realism():
    products = generate_product_catalogue()
    events = generate_synthetic_events(products)

    assert len(events) >= 500

    customers = set(e["customer_id"] for e in events)
    assert len(customers) == 50

    event_types = set(e["event_type"] for e in events)
    assert all(et in event_types for et in ["order", "browse", "whatsapp_interaction", "profile_update"])

    for i, e in enumerate(events):
        if e["event_type"] == "order":
            cust_id = e["customer_id"]
            order_time = e["timestamp"]
            order_date = order_time.split("T")[0]

            for item in e["data"]["line_items"]:
                sku = item["sku"]

                for browse_e in events:
                    if (browse_e["customer_id"] == cust_id and
                        browse_e["event_type"] == "browse" and
                        browse_e["data"]["product_sku"] == sku and
                        browse_e["timestamp"].split("T")[0] == order_date):

                        assert browse_e["timestamp"] < order_time
