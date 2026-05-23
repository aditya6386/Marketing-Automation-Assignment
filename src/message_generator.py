import json

import re

import os

import random

from typing import Dict, Any, List, Optional

import google.generativeai as genai

from src.config import PROMPTS_DIR, PRODUCT_CATALOGUE_FILE, GEMINI_API_KEY

from src.models import OccasionDetectionResult, CustomerEvent, EmailMessage, WhatsAppMessage, PushMessage, CampaignMessage

CUSTOMER_NAMES = {

    f"CUST-{i:03d}": name for i, name in enumerate([

        "Fatima", "Alexander", "Yasmin", "Zayn", "Sarah", "Omar", "Amira", "Faisal",

        "Elena", "Amit", "Lucy", "Habibi", "Sophia", "Noah", "Leo", "Maya",

        "Tariq", "Mariam", "Zahra", "Youssef", "Layla", "Mustafa", "Nour", "Hamdan",

        "Reem", "Kareem", "Salma", "Khaled", "Dana", "Rashed", "Shamma", "Zayed",

        "Latifa", "Maktoum", "Hessa", "Abdulla", "Sultan", "Saeed", "Alia", "Meera",

        "Hamad", "Ayesha", "Majid", "Hind", "Butti", "Salim", "Faris", "Mariyah",

        "Nora", "John"

    ], 1)

}

def get_customer_name(cust_id: str) -> str:

    return CUSTOMER_NAMES.get(cust_id, "Valued Guest")

class ContentSafetyError(Exception):

    pass

def apply_content_safety_filter(

    channel: str,

    content: Dict[str, Any],

    products: List[Dict[str, Any]],

    occasion: str

) -> Dict[str, Any]:

    scrub_words = [r"\bdiscount\b", r"\bsale\b", r"\bpromo\b", r"\bdeal\b", r"\boffer\b", r"\bsave\b", r"\bcoupon\b", r"%", r"\boff\b"]

    fields_to_check = []

    if channel == "email":

        fields_to_check.append(("subject", content.get("subject", "")))

        fields_to_check.append(("body", content.get("body", "")))

    elif channel == "whatsapp":

        fields_to_check.append(("template_body", content.get("template_body", "")))

    elif channel == "push":

        fields_to_check.append(("text", content.get("text", "")))

    for name, text in fields_to_check:

        if not text:

            continue

        for pattern in scrub_words:

            if re.search(pattern, text, re.IGNORECASE):

                text = re.sub(pattern, "exclusive release", text, flags=re.IGNORECASE)

                content[name] = text

        if occasion == "eid":

            forbid = [r"\bwine\b", r"\balcohol\b", r"\bpork\b", r"\bham\b", r"\bbacon\b", r"\bchampagne\b"]

            for f_pattern in forbid:

                if re.search(f_pattern, text, re.IGNORECASE):

                    text = re.sub(f_pattern, "sparkling juice", text, flags=re.IGNORECASE)

                    content[name] = text

    sku_match = re.search(r"ZUV-[A-Z]{3}-\d{3}", str(content))

    if sku_match:

        sku = sku_match.group(0)

        matching_prods = [p for p in products if p["sku"] == sku]

        if not matching_prods or not matching_prods[0]["available"]:

            valid_safe_product = get_safe_fallback_product(products, occasion)

            if channel == "push":

                content["deep_link"] = content["deep_link"].replace(sku, valid_safe_product["sku"])

    if channel == "whatsapp":

        body_text = content.get("template_body", "")

        if len(body_text) > 1024:

            content["template_body"] = body_text[:1020] + "..."

        if not content.get("has_opt_out_footer", False) or "stop" not in body_text.lower():

            if not body_text.endswith("."):

                body_text += "."

            content["template_body"] = body_text + " Reply STOP to opt out."

            content["has_opt_out_footer"] = True

    if channel == "push":

        push_text = content.get("text", "")

        if len(push_text) > 150:

            content["text"] = push_text[:146] + "..."

    return content

def get_safe_fallback_product(products: List[Dict[str, Any]], occasion: str) -> Dict[str, Any]:

    if occasion == "eid":

        safe = [p for p in products if p["available"] and p["cultural_flags"]["halal"] and p["cultural_flags"]["alcohol_free"]]

    else:

        safe = [p for p in products if p["available"]]

    for p in safe:

        if p["category"] in ["flowers", "chocolates"]:

            return p

    return safe[0]

def derive_customer_context(

    cust_id: str,

    recipient_name: Optional[str],

    cust_events: List[CustomerEvent],

    products: List[Dict[str, Any]]

) -> Dict[str, Any]:

    aov_prices = []

    category_prefs = []

    for e in cust_events:

        if e.event_type == "order":

            data = e.data

            if data.recipient_name == recipient_name or not recipient_name:

                aov_prices.append(data.total_aed)

                for item in data.line_items:

                    category_prefs.append(item.category)

    if aov_prices:

        avg_aed = sum(aov_prices) / len(aov_prices)

        price_range = f"{max(50, int(avg_aed * 0.8))} - {int(avg_aed * 1.2)}"

    else:

        price_range = "200 - 450"

    fav_category = "flowers"

    if category_prefs:

        fav_category = max(set(category_prefs), key=category_prefs.count)

    return {

        "price_range": price_range,

        "favorite_category": fav_category

    }

def generate_luxury_fallback_message(

    channel: str,

    cust_name: str,

    recipient_name: str,

    recipient_relationship: str,

    occasion: str,

    product_name: str,

    product_sku: str

) -> Dict[str, Any]:

    rel_label = recipient_relationship or "loved one"

    recip_label = recipient_name or "them"

    if channel == "email":

        subjects = {

            "birthday": [

                f"Curated Elegance for {recip_label}'s Special Day",

                f"Make {recip_label}'s Birthday Truly Majestic"

            ],

            "anniversary": [

                f"Honoring Your Beautiful Journey Together",

                f"A Celebration of Enduring Love"

            ],

            "eid": [

                f"Wishing You and Your Family a Blessed Eid al-Adha",

                f"Eid Mubarak: Send Exquisite Blessings with Zuvees"

            ],

            "valentines": [

                f"Express Your Heart's Deepest Sentiments",

                f"Infinity Romance: A Velvet Tribute to Your Love"

            ],

            "mothers_day": [

                f"Celebrating the Extraordinary Grace of Your Mother",

                f"Honoring the Queen of Your Heart This Mother's Day"

            ]

        }

        subj_list = subjects.get(occasion, [f"Curated Luxuries for Your Upcoming Gifting Occasion"])

        subject = random.choice(subj_list)

        if occasion == "eid":

            body = (

                f"Dear {cust_name},\n\n"

                f"On this blessed occasion of Eid al-Adha, we send our warmest prayers of peace and prosperity. "

                f"Gifting during Eid is a beautiful tradition of sharing love and appreciation. "

                f"To make your celebrations elegant, we recommend our signature {product_name}, hand-curated "

                f"and delivered with Zuvees' bespoke 60-minute white-glove service. "

                f"Let us handle the details while you share moments of blessings with family.\n\n"

                f"Warmest regards,\nThe Zuvees Concierge"

            )

        elif occasion == "mothers_day":

            body = (

                f"Dear {cust_name},\n\n"

                f"A mother's love is a guiding light, elegant and selfless. As Mother's Day approaches, "

                f"celebrating the woman who gave you everything becomes a beautiful privilege. "

                f"Our exquisite {product_name} is designed to convey your deepest gratitude, pairing hand-selected blooms "

                f"with premium treats. Allow us to deliver an unforgettable surprise in Dubai with video approval before dispatch.\n\n"

                f"Warmest regards,\nThe Zuvees Concierge"

            )

        else:

            body = (

                f"Dear {cust_name},\n\n"

                f"Life's most beautiful chapters are written through the gifts of appreciation we share. "

                f"As the upcoming {occasion} for your {rel_label}, {recip_label}, approaches, we are delighted to "

                f"help you orchestrate the perfect gesture. We suggest our highly desired {product_name}, "

                f"handcrafted by our master artisans to deliver absolute joy. "

                f"With Zuvees' premium real-time delivery and video approval, your heartfelt wishes arrive beautifully.\n\n"

                f"Warmest regards,\nThe Zuvees Concierge"

            )

        return {"subject": subject, "body": body}

    elif channel == "whatsapp":

        if occasion == "eid":

            template = "Dear {{1}}, celebrate this blessed Eid al-Adha with those who matter most. We highly recommend sending our signature {{3}} to {{2}}, hand-delivered across the UAE. Reply STOP to opt out."

        elif occasion == "mothers_day":

            template = "Dear {{1}}, honor your mother this Mother's Day. Express your deep gratitude with our handcrafted {{3}} delivered to {{2}} in 60 minutes. Reply STOP to unsubscribe."

        else:

            template = "Hello {{1}}, make your {{2}}'s upcoming {occasion} unforgettable. Send our beautiful {{3}}, featuring premium curation and live delivery tracking. Reply STOP to opt out.".replace("{occasion}", occasion)

        return {

            "template_body": template,

            "variables": [cust_name, recip_label, product_name],

            "has_opt_out_footer": True

        }

    else:

        if occasion == "eid":

            text = f"Dear {cust_name}, share blessed moments this Eid al-Adha. Send our premium, halal-certified collections."

        elif occasion == "mothers_day":

            text = f"Hi {cust_name}, honor Mom with the elegance she deserves. Order our signature bouquets today."

        else:

            text = f"Hi {cust_name}, {recip_label}'s {occasion} is coming up. Make it extraordinary with our Zuvees collection."

        return {

            "text": text[:145],

            "deep_link": f"zuvees://products/{product_sku}"

        }

def generate_campaign_message(

    cust_id: str,

    occasion_res: OccasionDetectionResult,

    cust_events: List[CustomerEvent],

    products: List[Dict[str, Any]]

) -> CampaignMessage:

    cust_name = get_customer_name(cust_id)

    r_name = occasion_res.recipient_name or "Self"

    r_rel = occasion_res.recipient_relationship or "self"

    occ = occasion_res.occasion

    context = derive_customer_context(cust_id, occasion_res.recipient_name, cust_events, products)

    eligible = [p for p in products if p["available"]]

    if occ == "eid":

        eligible = [p for p in eligible if p["cultural_flags"]["halal"] and p["cultural_flags"]["alcohol_free"]]

    occ_matches = [p for p in eligible if occ in p["occasion_tags"]]

    if occ_matches:

        eligible = occ_matches

    cat_matches = [p for p in eligible if p["category"] == context["favorite_category"]]

    if cat_matches:

        eligible = cat_matches

    recommended_product = random.choice(eligible) if eligible else get_safe_fallback_product(products, occ)

    variables = {

        "customer_name": cust_name,

        "recipient_name": r_name,

        "recipient_relationship": r_rel,

        "occasion": occ,

        "occasion_date": occasion_res.predicted_date,

        "preferred_price_range": context["price_range"],

        "product_preferences": context["favorite_category"],

        "product_name": recommended_product["name"],

        "product_sku": recommended_product["sku"]

    }

    email_data = None

    whatsapp_data = None

    push_data = None

    llm_run_successful = False

    if GEMINI_API_KEY:

        try:

            genai.configure(api_key=GEMINI_API_KEY)

            with open(PROMPTS_DIR / "system_message.txt", "r") as f:

                system_instruction = f.read()

            model = genai.GenerativeModel(

                model_name="gemini-1.5-flash",

                generation_config={"response_mime_type": "application/json"},

                system_instruction=system_instruction

            )

            with open(PROMPTS_DIR / "email_prompt.txt", "r") as f:

                email_prompt = f.read()

            for k, v in variables.items():

                email_prompt = email_prompt.replace(f"{{{{{k}}}}}", str(v))

            resp = model.generate_content(email_prompt)

            email_data = json.loads(resp.text)

            with open(PROMPTS_DIR / "whatsapp_prompt.txt", "r") as f:

                wa_prompt = f.read()

            for k, v in variables.items():

                wa_prompt = wa_prompt.replace(f"{{{{{k}}}}}", str(v))

            resp = model.generate_content(wa_prompt)

            whatsapp_data = json.loads(resp.text)

            with open(PROMPTS_DIR / "push_prompt.txt", "r") as f:

                push_prompt = f.read()

            for k, v in variables.items():

                push_prompt = push_prompt.replace(f"{{{{{k}}}}}", str(v))

            resp = model.generate_content(push_prompt)

            push_data = json.loads(resp.text)

            llm_run_successful = True

        except Exception as e:

            print(f"Gemini API execution failed: {e}. Falling back to high-fidelity copy generator.")

    if not llm_run_successful:

        email_data = generate_luxury_fallback_message(

            "email", cust_name, r_name, r_rel, occ, recommended_product["name"], recommended_product["sku"]

        )

        whatsapp_data = generate_luxury_fallback_message(

            "whatsapp", cust_name, r_name, r_rel, occ, recommended_product["name"], recommended_product["sku"]

        )

        push_data = generate_luxury_fallback_message(

            "push", cust_name, r_name, r_rel, occ, recommended_product["name"], recommended_product["sku"]

        )

    email_clean = apply_content_safety_filter("email", email_data, products, occ)

    whatsapp_clean = apply_content_safety_filter("whatsapp", whatsapp_data, products, occ)

    push_clean = apply_content_safety_filter("push", push_data, products, occ)

    return CampaignMessage(

        email=EmailMessage(subject=email_clean["subject"], body=email_clean["body"]),

        whatsapp=WhatsAppMessage(

            template_body=whatsapp_clean["template_body"],

            variables=whatsapp_clean["variables"],

            has_opt_out_footer=whatsapp_clean["has_opt_out_footer"]

        ),

        push=PushMessage(text=push_clean["text"], deep_link=push_clean["deep_link"])

    )

if __name__ == "__main__":

    print("Message Generator module loaded successfully.")

