import sys
import os
import json
from src.config import SYNTHETIC_EVENTS_FILE, PRODUCT_CATALOGUE_FILE, OCCASION_DETECTION_FILE
from src.data_generator import main as generate_data
from src.occasion_detector import run_occasion_detection
from src.decision_engine import run_campaign_decision_engine
from src.self_evaluator import main as run_self_evaluation

def main():
    print("==================================================")
    print("   ZUVEES INTELLIGENT MARKETING AUTOMATION ENGINE  ")
    print("==================================================")

    if not SYNTHETIC_EVENTS_FILE.exists() or not PRODUCT_CATALOGUE_FILE.exists():
        print("Data files not found. Triggering synthetic data generation...")
        try:
            generate_data()
        except Exception as e:
            print(f"CRITICAL: Failed to generate synthetic data: {e}")
            sys.exit(1)
    else:
        print("Pre-existing data files detected. Proceeding...")

    with open(PRODUCT_CATALOGUE_FILE, "r") as f:
        products = json.load(f)

    print("\n--- Running Stage 1: Occasion Detection Engine ---")
    try:
        detections = run_occasion_detection()
    except Exception as e:
        print(f"CRITICAL: Occasion detection failed: {e}")
        sys.exit(1)

    print("\n--- Running Stage 2: STO & Campaign Decision Engine ---")
    try:
        schedule = run_campaign_decision_engine(detections, products)
    except Exception as e:
        print(f"CRITICAL: Decision engine failed: {e}")
        sys.exit(1)

    print("\n--- Running Stage 3: Self-Evaluation Auditor ---")
    try:
        run_self_evaluation()
    except Exception as e:
        print(f"WARNING: Self-evaluation generation failed: {e}")

    print("\n==================================================")
    print("   PIPELINE COMPLETED SUCCESSFULLY!              ")
    print("==================================================")

if __name__ == "__main__":
    main()
