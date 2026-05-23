import json

import random

import uuid

from datetime import datetime, timedelta

import pytz

from src.config import PRODUCT_CATALOGUE_FILE, SYNTHETIC_EVENTS_FILE

random.seed(42)

TIMEZONES = [

    "Asia/Dubai",

    "Europe/London",

    "America/Toronto"

]

CATEGORIES = ["flowers", "cakes", "chocolates", "hampers", "perfumes", "combos"]

RELATIONSHIPS = ["mother", "spouse", "friend", "colleague", "child", "sibling"]

RECIPIENT_NAMES = {

    "mother": ["Mom", "Mother", "Mama"],

    "spouse": ["Sarah", "Emma", "John", "David", "Habibi"],

    "friend": ["Elena", "Amit", "Faisal", "Lucy", "Omar"],

    "colleague": ["Boss", "Manager", "Alice", "Bob"],

    "child": ["Sophia", "Noah", "Leo", "Maya"],

    "sibling": ["Brother", "Sister", "Yasmin", "Zayn"]

}

def generate_product_catalogue() -> list:

    products = []

    flower_adjectives = ["Royal", "Velvet", "Desert Rose", "Opulent", "Majestic", "Emirati", "Infinity", "Elysian"]

    cake_adjectives = ["Signature Gold", "Belgian Chocolate", "Pistachio Rose", "Salted Caramel", "Saffron Velvet", "Decadent"]

    chocolate_adjectives = ["Artisanal Truffle", "Swiss Praline", "Gold Dust", "Ruby Cocoa", "Dark Ganache"]

    hamper_adjectives = ["Luxury Celebration", "Grand Eid", "Premium Gourmet", "Arabian Night", "Executive", "Zuvees Select"]

    perfume_adjectives = ["Oud Majestic", "Ambra Sultan", "Musk Jasmine", "Rose Incense", "Royal Sandalwood"]

    sku_counter = 1

    for category in CATEGORIES:

        num_items = 17 if category in ["flowers", "cakes", "chocolates", "hampers"] else 16

        for i in range(num_items):

            sku = f"ZUV-{category[:3].upper()}-{sku_counter:03d}"

            sku_counter += 1

            if category == "flowers":

                name = f"{random.choice(flower_adjectives)} {random.choice(['Bouquet', 'Arrangement', 'Orchids', 'Lilies', 'Red Roses'])}"

                price = random.choice([150, 250, 350, 450, 650, 950])

                tags = ["birthday", "anniversary", "valentines", "womens_day", "mothers_day"]

            elif category == "cakes":

                name = f"{random.choice(cake_adjectives)} {random.choice(['Gourmet Cake', 'Cheesecake', 'Fudge Cake', 'Gateau'])}"

                price = random.choice([120, 180, 240, 320, 450])

                tags = ["birthday", "anniversary", "eid", "christmas"]

            elif category == "chocolates":

                name = f"{random.choice(chocolate_adjectives)} {random.choice(['Gift Box', 'Collection', 'Selection Platter'])}"

                price = random.choice([90, 150, 220, 350, 500])

                tags = ["birthday", "eid", "christmas", "valentines"]

            elif category == "hampers":

                name = f"{random.choice(hamper_adjectives)} {random.choice(['Hamper', 'Basket', 'Gift Chest'])}"

                price = random.choice([390, 550, 750, 990, 1490])

                tags = ["eid", "christmas", "anniversary", "mothers_day"]

            elif category == "perfumes":

                name = f"{random.choice(perfume_adjectives)} {random.choice(['Eau de Parfum', 'Extract', 'Attar Collection'])}"

                price = random.choice([250, 380, 490, 650, 890])

                tags = ["birthday", "anniversary", "valentines", "eid"]

            else:

                name = f"Zuvees {random.choice(['Royal Rose & Cake', 'Lux Perfume & Flowers', 'Eid Indulgence', 'Ultimate Romance Box'])}"

                price = random.choice([290, 450, 590, 790, 1190])

                tags = ["birthday", "anniversary", "valentines", "eid", "mothers_day"]

            is_cake_or_hamper = category in ["cakes", "hampers", "chocolates"]

            alcohol_free = True

            halal = True

            vegan = True

            if is_cake_or_hamper and random.random() < 0.15:

                alcohol_free = False

                halal = False

                vegan = False

            elif is_cake_or_hamper and random.random() < 0.25:

                vegan = False

            if category == "flowers":

                vegan = True

            cultural_flags = {

                "alcohol_free": alcohol_free,

                "halal": halal,

                "vegan": vegan

            }

            if "eid" in tags:

                cultural_flags["alcohol_free"] = True

                cultural_flags["halal"] = True

            products.append({

                "sku": sku,

                "name": name,

                "category": category,

                "price_aed": float(price),

                "occasion_tags": tags,

                "cultural_flags": cultural_flags,

                "available": random.random() < 0.95

            })

    return products

def generate_synthetic_events(products: list) -> list:

    events = []

    start_date = datetime(2025, 4, 1, 0, 0, 0, tzinfo=pytz.UTC)

    end_date = datetime(2026, 5, 25, 23, 59, 59, tzinfo=pytz.UTC)

    customers = []

    for c_id in range(1, 51):

        customer_id = f"CUST-{c_id:03d}"

        if c_id <= 35:

            tz = "Asia/Dubai"

        elif c_id <= 43:

            tz = "Europe/London"

        else:

            tz = "America/Toronto"

        if c_id % 5 == 0:

            persona = "active_gifter"

        elif c_id % 5 == 1:

            persona = "whatsapp_centric"

        elif c_id % 5 == 2:

            persona = "email_centric"

        elif c_id % 5 == 3:

            persona = "islamic_centric"

        else:

            persona = "quiet_gifter"

        customers.append({

            "id": customer_id,

            "timezone": tz,

            "persona": persona,

            "events_count": 0

        })

    customer_profiles = {}

    for cust in customers:

        c_id = cust["id"]

        persona = cust["persona"]

        profile = {

            "birthdays": [],

            "anniversaries": [],

            "recipients": {}

        }

        if persona == "active_gifter" or random.random() < 0.6:

            bday_month = random.choice([4, 5, 6, 7, 8, 9, 10, 11, 12])

            bday_day = random.randint(1, 28)

            profile["birthdays"].append((bday_month, bday_day, "Self"))

            anniv_month = random.choice([5, 6, 9, 10])

            anniv_day = random.randint(1, 28)

            spouse_name = random.choice(RECIPIENT_NAMES["spouse"])

            profile["anniversaries"].append((anniv_month, anniv_day, spouse_name))

        num_recipients = 3 if persona == "active_gifter" else (2 if persona != "quiet_gifter" else 1)

        relations = random.sample(RELATIONSHIPS, num_recipients)

        for rel in relations:

            name = random.choice(RECIPIENT_NAMES[rel])

            profile["recipients"][name] = {

                "relationship": rel,

                "birthday": (random.randint(1, 12), random.randint(1, 28))

            }

        customer_profiles[c_id] = profile

    current_day = start_date

    while current_day <= end_date:

        multiplier = 1.0

        month = current_day.month

        day = current_day.day

        if month == 2 and 7 <= day <= 14:

            multiplier = 6.0

        elif month == 12 and 15 <= day <= 25:

            multiplier = 5.0

        elif current_day.year == 2025 and month == 6 and 1 <= day <= 7:

            multiplier = 4.5

        elif current_day.year == 2026 and month == 3 and 12 <= day <= 20:

            multiplier = 4.5

        elif month == 3 and 15 <= day <= 21:

            multiplier = 3.0

        base_probability = 0.05

        for cust in customers:

            c_id = cust["id"]

            tz_str = cust["timezone"]

            persona = cust["persona"]

            profile = customer_profiles[c_id]

            if c_id in ["CUST-048", "CUST-049", "CUST-050"] and current_day < datetime(2026, 5, 20, tzinfo=pytz.UTC):

                continue

            prob = base_probability * multiplier

            if persona == "quiet_gifter":

                prob *= 0.4

            elif persona == "active_gifter":

                prob *= 1.8

            if random.random() < prob:

                local_tz = pytz.timezone(tz_str)

                session_hour = random.choice([9, 10, 11, 14, 15, 17, 18, 20, 21])

                local_session_time = local_tz.localize(datetime(current_day.year, current_day.month, current_day.day, session_hour, random.randint(0, 30), 0))

                utc_session_time = local_session_time.astimezone(pytz.UTC)

                session_type = "browse"

                if persona == "islamic_centric" and ((current_day.year == 2025 and month == 6 and 1 <= day <= 7) or (current_day.year == 2026 and month == 3 and 12 <= day <= 20)):

                    session_type = "order"

                elif random.random() < 0.4:

                    session_type = "order"

                elif random.random() < 0.3:

                    session_type = "whatsapp"

                if random.random() < 0.05:

                    session_type = "profile_update"

                if session_type == "profile_update":

                    field = random.choice(["birthday", "anniversary"])

                    if field == "birthday" and profile["birthdays"]:

                        val_m, val_d, _ = profile["birthdays"][0]

                        value = f"1990-{val_m:02d}-{val_d:02d}"

                        recipient = None

                    elif field == "anniversary" and profile["anniversaries"]:

                        val_m, val_d, r_name = profile["anniversaries"][0]

                        value = f"2018-{val_m:02d}-{val_d:02d}"

                        recipient = r_name

                    else:

                        value = f"1993-06-{random.randint(1, 28):02d}"

                        recipient = None

                    events.append({

                        "event_id": str(uuid.uuid4()),

                        "customer_id": c_id,

                        "event_type": "profile_update",

                        "timestamp": utc_session_time.isoformat(),

                        "data": {

                            "field": field,

                            "value": value,

                            "recipient_name": recipient

                        }

                    })

                    cust["events_count"] += 1

                elif session_type == "whatsapp":

                    direction = "inbound" if random.random() < 0.4 else "outbound"

                    read = True if (persona == "whatsapp_centric" or random.random() < 0.7) else False

                    opted_out = False

                    if c_id == "CUST-015" and current_day > datetime(2025, 11, 1, tzinfo=pytz.UTC):

                        opted_out = True

                    events.append({

                        "event_id": str(uuid.uuid4()),

                        "customer_id": c_id,

                        "event_type": "whatsapp_interaction",

                        "timestamp": utc_session_time.isoformat(),

                        "data": {

                            "direction": direction,

                            "template_name": "marketing_broadcast" if direction == "outbound" else None,

                            "read": read,

                            "opted_out": opted_out

                        }

                    })

                    cust["events_count"] += 1

                elif session_type == "browse":

                    prod = random.choice(products)

                    events.append({

                        "event_id": str(uuid.uuid4()),

                        "customer_id": c_id,

                        "event_type": "browse",

                        "timestamp": utc_session_time.isoformat(),

                        "data": {

                            "page_url": f"https://zuvees.ae/products/{prod['sku'].lower()}",

                            "product_sku": prod["sku"],

                            "category": prod["category"],

                            "time_spent_seconds": float(random.randint(15, 240))

                        }

                    })

                    cust["events_count"] += 1

                elif session_type == "order":

                    recipient_name = None

                    recipient_rel = None

                    occasion_tag = "birthday"

                    if month == 2:

                        occasion_tag = "valentines"

                        recipient_rel = "spouse"

                    elif month == 3 and 10 <= day <= 22:

                        occasion_tag = "mothers_day"

                        recipient_rel = "mother"

                    elif month == 12:

                        occasion_tag = "christmas"

                        recipient_rel = random.choice(["spouse", "friend", "colleague"])

                    elif persona == "islamic_centric" or (c_id in ["CUST-005", "CUST-010", "CUST-020"] and month in [6, 3]):

                        occasion_tag = "eid"

                        recipient_rel = random.choice(["mother", "sibling", "friend"])

                    else:

                        occasion_tag = random.choice(["birthday", "anniversary"])

                        recipient_rel = random.choice(RELATIONSHIPS)

                    if profile["recipients"]:

                        matching_names = [n for n, details in profile["recipients"].items() if details["relationship"] == recipient_rel]

                        if matching_names:

                            recipient_name = matching_names[0]

                    if not recipient_name:

                        recipient_name = random.choice(RECIPIENT_NAMES[recipient_rel or "friend"])

                        if not recipient_rel:

                            recipient_rel = "friend"

                        profile["recipients"][recipient_name] = {

                            "relationship": recipient_rel,

                            "birthday": (random.randint(1, 12), random.randint(1, 28))

                        }

                    eligible_products = [p for p in products if occasion_tag in p["occasion_tags"] and p["available"]]

                    if not eligible_products:

                        eligible_products = [p for p in products if p["available"]]

                    num_items = random.choice([1, 2, 3])

                    selected_products = random.sample(eligible_products, min(num_items, len(eligible_products)))

                    for index, prod in enumerate(selected_products):

                        browse_time = utc_session_time - timedelta(minutes=(20 - index * 5))

                        events.append({

                            "event_id": str(uuid.uuid4()),

                            "customer_id": c_id,

                            "event_type": "browse",

                            "timestamp": browse_time.isoformat(),

                            "data": {

                                "page_url": f"https://zuvees.ae/products/{prod['sku'].lower()}",

                                "product_sku": prod["sku"],

                                "category": prod["category"],

                                "time_spent_seconds": float(random.randint(45, 180))

                            }

                        })

                        cust["events_count"] += 1

                    line_items = []

                    total_aed = 0.0

                    for prod in selected_products:

                        line_items.append({

                            "sku": prod["sku"],

                            "name": prod["name"],

                            "price": prod["price_aed"],

                            "category": prod["category"]

                        })

                        total_aed += prod["price_aed"]

                    order_id = f"ORD-{random.randint(100000, 999999)}"

                    delivery_areas = {

                        "Asia/Dubai": ["Al Quoz, Dubai", "Marina, Dubai", "Al Nahyan, Abu Dhabi", "Khalifa City, Abu Dhabi"],

                        "Europe/London": ["Kensington, London", "Chelsea, London"],

                        "America/Toronto": ["Downtown, Toronto", "North York, Toronto"]

                    }

                    events.append({

                        "event_id": str(uuid.uuid4()),

                        "customer_id": c_id,

                        "event_type": "order",

                        "timestamp": utc_session_time.isoformat(),

                        "data": {

                            "order_id": order_id,

                            "line_items": line_items,

                            "occasion_tag": occasion_tag,

                            "recipient_name": recipient_name,

                            "recipient_relationship": recipient_rel,

                            "total_aed": total_aed,

                            "delivery_area": random.choice(delivery_areas.get(tz_str, ["Dubai"]))

                        }

                    })

                    cust["events_count"] += 1

                    post_order_days = random.randint(1, 3)

                    post_order_time = utc_session_time + timedelta(days=post_order_days, hours=random.choice([-2, 1, 3]))

                    if persona == "email_centric" or random.random() < 0.5:

                        events.append({

                            "event_id": str(uuid.uuid4()),

                            "customer_id": c_id,

                            "event_type": "browse",

                            "timestamp": post_order_time.isoformat(),

                            "data": {

                                "page_url": "https://zuvees.ae/products/email-campaign",

                                "product_sku": selected_products[0]["sku"],

                                "category": selected_products[0]["category"],

                                "time_spent_seconds": float(random.randint(30, 90))

                            }

                        })

                        cust["events_count"] += 1

                    if persona == "whatsapp_centric" or random.random() < 0.6:

                        if c_id != "CUST-015":

                            events.append({

                                "event_id": str(uuid.uuid4()),

                                "customer_id": c_id,

                                "event_type": "whatsapp_interaction",

                                "timestamp": post_order_time.isoformat(),

                                "data": {

                                    "direction": "outbound",

                                    "template_name": "delivery_feedback",

                                    "read": True,

                                    "opted_out": False

                                }

                            })

                            cust["events_count"] += 1

        current_day += timedelta(days=1)

    for cust in customers:

        c_id = cust["id"]

        has_events = any(e["customer_id"] == c_id for e in events)

        if not has_events:

            tz_str = cust["timezone"]

            local_tz = pytz.timezone(tz_str)

            local_event_time = local_tz.localize(datetime(2026, 5, 24, 10, 15, 0))

            utc_event_time = local_event_time.astimezone(pytz.UTC)

            available_products = [p for p in products if p["available"]]

            prod = random.choice(available_products)

            events.append({

                "event_id": str(uuid.uuid4()),

                "customer_id": c_id,

                "event_type": "browse",

                "timestamp": utc_event_time.isoformat(),

                "data": {

                    "page_url": f"https://zuvees.ae/products/{prod['sku'].lower()}",

                    "product_sku": prod["sku"],

                    "category": prod["category"],

                    "time_spent_seconds": float(random.randint(20, 60))

                }

            })

            cust["events_count"] += 1

    events.sort(key=lambda x: x["timestamp"])

    print(f"Generated {len(events)} synthetic events for {len(customers)} customers.")

    return events

def main():

    print("Generating Product Catalogue...")

    products = generate_product_catalogue()

    with open(PRODUCT_CATALOGUE_FILE, "w") as f:

        json.dump(products, f, indent=2)

    print(f"Successfully saved 100 products to {PRODUCT_CATALOGUE_FILE}")

    print("Generating Customer Events...")

    events = generate_synthetic_events(products)

    unique_custs = set(e["customer_id"] for e in events)

    print(f"Unique customers in events: {len(unique_custs)}")

    with open(SYNTHETIC_EVENTS_FILE, "w") as f:

        json.dump(events, f, indent=2)

    print(f"Successfully saved {len(events)} events to {SYNTHETIC_EVENTS_FILE}")

if __name__ == "__main__":

    main()

