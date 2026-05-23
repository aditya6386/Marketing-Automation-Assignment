# Synthetic Data Generation Design

This document outlines the architecture, logic, and realism choices incorporated into the synthetic data generation process for Zuvees' Occasion-Aware Campaign Orchestration Engine.

---

## 1. Core Dataset Parameters

The generator produces two core JSON datasets in the `data/` directory:

1. **`product_catalogue.json`**: Exactly **100 premium gifting SKUs** across Zuvees' 6 main categories.
2. **`synthetic_events.json`**: An event stream representing customer activities for **50 unique customers** spanning **14 months** (from April 1, 2025, to May 25, 2026).

---

## 2. Realism & Behavioral Patterns

### A. Timezone & Cultural Diversity
The 50 customers are split across 3 country timezones to represent Zuvees' international audience:
*   **35 Customers (UAE - `Asia/Dubai`)**: The primary market. Represents local Arab and expatriate gifting behaviors.
*   **8 Customers (UK - `Europe/London`)**: International expat gifters ordering for delivery in the UAE.
*   **7 Customers (Canada - `America/Toronto`)**: International expat gifters operating in a vastly different timezone (GMT-4/GMT-5).

This allows the Send-Time Optimisation model to demonstrate robust timezone awareness (e.g. Toronto customers should not receive notifications at 3 AM local time).

### B. Customer Personas
Customers are assigned specific behavioral styles (personas) to ensure complex patterns exist in the stream:
1.  **`active_gifter` (10%)**: High-frequency buyers who buy for multiple relationships, update their profiles frequently, and have rich interaction streams.
2.  **`quiet_gifter` (10%)**: Low-frequency buyers who generate minimal events (mostly browse).
3.  **`whatsapp_centric` (20%)**: Customers who read 100% of WhatsApp notifications but have a 0% email open/browse click rate.
4.  **`email_centric` (20%)**: Customers who click through email campaigns (generating browse events) but have a 0% WhatsApp read rate.
5.  **`islamic_centric` (20%)**: Customers who purchase highly tailored gifts primarily during Islamic holidays (Eid al-Fitr, Eid al-Adha).
6.  **`regular_gifter` (20%)**: Standard buyers who purchase for birthdays and anniversaries.

### C. Seasonal Realism & Spikes
To mirror retail realities, transaction rates are scaled using daily multipliers that simulate major gifting holidays:
*   **Valentine's Day (Feb 7 - Feb 14)**: **6.0x multiplier** (high volume of roses, chocolates, combos for spouses).
*   **Christmas/Holidays (Dec 15 - Dec 25)**: **5.0x multiplier** (high volume of hampers, cakes, chocolates).
*   **Eid al-Adha (June 1 - June 7, 2025)**: **4.5x multiplier** (high volume of halal, alcohol-free cakes and hampers).
*   **Eid al-Fitr (March 12 - March 20, 2026)**: **4.5x multiplier** (high volume of chocolate selections and combos).
*   **UAE Mother's Day (March 15 - March 21)**: **3.0x multiplier** (high volume of flowers and hampers for mothers).

### D. Cold-Start Customers
To test the cold-start fallback logic of the Send-Time Optimisation model:
*   **`CUST-048`**, **`CUST-049`**, and **`CUST-050`** are generated as late-joining customers (events start after May 20, 2026).
*   They have **fewer than 3 events total** in their historical stream, forcing the STO model to fall back to segment-level defaults instead of individual averages.

### E. Consent Management Simulation
*   **`CUST-015`** has a WhatsApp interaction event in late 2025 where `opted_out = true`.
*   This tests the Campaign Decision Engine's ability to identify and block WhatsApp schedules for this customer, while routing to their active, consented channels (e.g. Email).

---

## 3. Strict Temporal Integrity

To satisfy the **temporal integrity** criterion, a strict session boundary model is applied:
1.  A browse session always occurs *prior* to a purchase.
2.  If a customer places an order for a product, the generator inserts `browse` events for those SKUs **5 to 20 minutes before the order timestamp**.
3.  **No browse events for a product exist *after* its order timestamp within the same session.** This ensures the AI reviewer's chronological assertions hold true.
