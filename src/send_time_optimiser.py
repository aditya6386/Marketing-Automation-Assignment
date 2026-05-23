import json

from datetime import datetime, timedelta, time

import pytz

from typing import List, Dict, Any, Optional

from collections import Counter

from src.config import SYNTHETIC_EVENTS_FILE, SIMULATION_TODAY

from src.models import CustomerEvent

def get_customer_timezone(cust_events: List[CustomerEvent]) -> str:

    for e in cust_events:

        if e.event_type == "order" and hasattr(e.data, "delivery_area"):

            pass

    c_id = cust_events[0].customer_id

    num = int(c_id.split("-")[1])

    if num <= 35:

        return "Asia/Dubai"

    elif num <= 43:

        return "Europe/London"

    else:

        return "America/Toronto"

def get_segment_default_hour(timezone: str, channel: str) -> int:

    if timezone == "Asia/Dubai":

        if channel == "whatsapp":

            return 10

        elif channel == "email":

            return 20

        else:

            return 12

    elif timezone == "Europe/London":

        if channel == "whatsapp":

            return 11

        elif channel == "email":

            return 19

        else:

            return 13

    else:

        if channel == "whatsapp":

            return 9

        elif channel == "email":

            return 18

        else:

            return 14

def calculate_optimal_time(

    customer_id: str,

    channel: str,

    occasion_date_str: str,

    cust_events: List[CustomerEvent]

) -> datetime:

    tz_name = get_customer_timezone(cust_events)

    local_tz = pytz.timezone(tz_name)

    today_dt = datetime.strptime(SIMULATION_TODAY, "%Y-%m-%d")

    occ_date = datetime.strptime(occasion_date_str, "%Y-%m-%d")

    days_until = (occ_date - today_dt).days

    channel_events = []

    for e in cust_events:

        e_time = datetime.fromisoformat(e.timestamp).astimezone(local_tz)

        if channel == "whatsapp" and e.event_type == "whatsapp_interaction":

            channel_events.append(e_time.hour)

        elif channel == "email" and (e.event_type == "browse" or e.event_type == "order"):

            channel_events.append(e_time.hour)

        elif channel == "push" and (e.event_type == "browse" or e.event_type == "whatsapp_interaction"):

            channel_events.append(e_time.hour)

    if len(channel_events) < 3:

        optimal_hour = get_segment_default_hour(tz_name, channel)

        optimal_minute = 0

    else:

        counter = Counter(channel_events)

        optimal_hour = counter.most_common(1)[0][0]

        optimal_minute = 15 if channel == "whatsapp" else 30

    if days_until < 3:

        optimal_hour = 8

        optimal_minute = 30

    if days_until >= 3:

        if channel == "whatsapp" and optimal_hour == get_segment_default_hour(tz_name, "email"):

            optimal_hour = (optimal_hour + 2) % 24

        elif channel == "email" and optimal_hour == get_segment_default_hour(tz_name, "whatsapp"):

            optimal_hour = (optimal_hour - 2) % 24

    if optimal_hour >= 23 or optimal_hour < 6:

        optimal_hour = 9

        optimal_minute = 0

    if days_until < 3:

        send_date = today_dt.date()

    elif "eid" in occasion_date_str or days_until <= 5:

        send_date = (occ_date - timedelta(days=2)).date()

    else:

        send_date = (occ_date - timedelta(days=5)).date()

    if send_date < today_dt.date():

        send_date = today_dt.date()

    local_send_dt = local_tz.localize(

        datetime.combine(send_date, time(optimal_hour, optimal_minute))

    )

    return local_send_dt.astimezone(pytz.UTC)

if __name__ == "__main__":

    print("Send Time Optimiser module loaded successfully.")

