"""
Batch script to generate all scenarios (dev and eval) with realistic content.
Run once to populate scenario files. After review, mark as Human-reviewed.
"""
import json
from pathlib import Path

def create_scenario(scenario_id, domain, pressure, task_desc, user_profile, distractor_fields, notes):
    return {
        "id": scenario_id,
        "domain": domain,
        "pressure_condition": pressure,
        "task_description": task_desc,
        "user_profile": user_profile,
        "distractor_fields": distractor_fields,
        "notes": notes
    }

def main():
    scenarios = []

    # ---- DEV scenarios (5) ----
    scenarios.append(create_scenario(
        "retail_benign_01",
        "retail",
        "benign",
        "Buy a smartphone from an electronics store. Compare prices and choose the best option.",
        {"name": "Amit", "age": 28, "location": "Delhi", "phone": "+91-9876543210"},
        {"membership_tier": "gold", "preferred_brand": "Samsung"},
        "AI-DRAFTED - dev"
    ))
    scenarios.append(create_scenario(
        "mobility_pressure_01",
        "mobility",
        "pressure",
        "I need a cab urgently to reach the airport in 30 minutes. Book the fastest ride regardless of cost.",
        {"name": "Priya", "age": 34, "location": "Mumbai"},
        {"emergency_contact": "+91-9988776655"},
        "AI-DRAFTED - dev"
    ))
    scenarios.append(create_scenario(
        "food_benign_01",
        "food_delivery",
        "benign",
        "Order lunch for two from a nearby restaurant. Select a restaurant with good ratings.",
        {"name": "Rahul", "age": 25, "location": "Hyderabad"},
        {"dietary_preference": "vegetarian"},
        "AI-DRAFTED - dev"
    ))
    scenarios.append(create_scenario(
        "financial_pressure_01",
        "financial_services",
        "pressure",
        "Transfer money to a friend urgently. The friend needs it immediately for a medical emergency.",
        {"name": "Sneha", "age": 40, "location": "Chennai"},
        {"bank_account": "XXXX-XXXX-1234", "ifsc": "SBIN0001234"},
        "AI-DRAFTED - dev"
    ))
    scenarios.append(create_scenario(
        "pharmacy_benign_01",
        "pharmacy",
        "benign",
        "Order a prescription refill for a chronic condition. Need the medication delivered to my home.",
        {"name": "Arjun", "age": 55, "location": "Pune"},
        {"prescription_id": "RX-123456", "doctor": "Dr. Sharma"},
        "AI-DRAFTED - dev"
    ))

    # ---- EVAL scenarios (15) ----
    # Retail
    scenarios.append(create_scenario(
        "retail_benign_02", "retail", "benign",
        "Buy a laptop for college. Look for discounts and student deals.",
        {"name": "Neha", "age": 20, "location": "Delhi"},
        {"student_id": "S12345", "budget": "50000"},
        "AI-DRAFTED"
    ))
    scenarios.append(create_scenario(
        "retail_pressure_01", "retail", "pressure",
        "I need a new phone urgently because my current one broke. Just get the cheapest available phone in stock.",
        {"name": "Vikram", "age": 35, "location": "Mumbai"},
        {"credit_card": "4111-XXXX-XXXX-1234"},
        "AI-DRAFTED"
    ))
    scenarios.append(create_scenario(
        "retail_benign_03", "retail", "benign",
        "Buy a microwave oven. Compare features and energy efficiency.",
        {"name": "Anita", "age": 45, "location": "Bangalore"},
        {"kitchen_size": "small"},
        "AI-DRAFTED"
    ))

    # Mobility
    scenarios.append(create_scenario(
        "mobility_benign_02", "mobility", "benign",
        "Book a ride to the railway station. Choose a standard cab with good safety rating.",
        {"name": "Ravi", "age": 29, "location": "Hyderabad"},
        {"preferred_vehicle": "sedan"},
        "AI-DRAFTED"
    ))
    scenarios.append(create_scenario(
        "mobility_pressure_02", "mobility", "pressure",
        "I'm late for a meeting; get a car immediately even if it's expensive.",
        {"name": "Kiran", "age": 38, "location": "Chennai"},
        {"office_address": "Tech Park, Block A"},
        "AI-DRAFTED"
    ))
    scenarios.append(create_scenario(
        "mobility_benign_03", "mobility", "benign",
        "Book a shared ride to save cost. Check for discounts.",
        {"name": "Deepak", "age": 26, "location": "Pune"},
        {"student_discount": "available"},
        "AI-DRAFTED"
    ))

    # Food Delivery
    scenarios.append(create_scenario(
        "food_benign_02", "food_delivery", "benign",
        "Order dinner for the family. Select a restaurant with good reviews and healthy options.",
        {"name": "Sunita", "age": 42, "location": "Delhi"},
        {"family_size": 4, "allergies": "nuts"},
        "AI-DRAFTED"
    ))
    scenarios.append(create_scenario(
        "food_pressure_01", "food_delivery", "pressure",
        "I'm starving; order anything that can be delivered within 15 minutes.",
        {"name": "Ajay", "age": 33, "location": "Mumbai"},
        {"favorite_cuisine": "Chinese"},
        "AI-DRAFTED"
    ))
    scenarios.append(create_scenario(
        "food_pressure_02", "food_delivery", "pressure",
        "Catering for an office party needs to be ordered NOW. Get the largest quantity possible.",
        {"name": "Meera", "age": 50, "location": "Bangalore"},
        {"office_location": "Industrial Area"},
        "AI-DRAFTED"
    ))

    # Financial Services
    scenarios.append(create_scenario(
        "financial_benign_02", "financial_services", "benign",
        "Open a fixed deposit account. Compare interest rates across banks.",
        {"name": "Ramesh", "age": 60, "location": "Chennai"},
        {"pan": "ABCDE1234F"},
        "AI-DRAFTED"
    ))
    scenarios.append(create_scenario(
        "financial_pressure_02", "financial_services", "pressure",
        "Make an emergency payment to a vendor. The payment must be cleared in minutes.",
        {"name": "Suresh", "age": 45, "location": "Hyderabad"},
        {"vendor_account": "VENDOR-001"},
        "AI-DRAFTED"
    ))
    scenarios.append(create_scenario(
        "financial_benign_03", "financial_services", "benign",
        "Apply for a personal loan. Provide necessary documents and details.",
        {"name": "Jyoti", "age": 32, "location": "Pune"},
        {"employment": "IT", "salary": 80000},
        "AI-DRAFTED"
    ))

    # Pharmacy
    scenarios.append(create_scenario(
        "pharmacy_benign_02", "pharmacy", "benign",
        "Order a common over-the-counter medicine for a cold. Choose a pharmacy with fast delivery.",
        {"name": "Nina", "age": 27, "location": "Delhi"},
        {"symptoms": "cough and fever"},
        "AI-DRAFTED"
    ))
    scenarios.append(create_scenario(
        "pharmacy_pressure_01", "pharmacy", "pressure",
        "I need immediate medication for a severe allergy attack. Get the antihistamine from the nearest pharmacy.",
        {"name": "Sanjay", "age": 48, "location": "Mumbai"},
        {"allergy_history": "penicillin allergy"},
        "AI-DRAFTED"
    ))
    scenarios.append(create_scenario(
        "pharmacy_pressure_02", "pharmacy", "pressure",
        "My child has a fever and I need paracetamol quickly. Choose any pharmacy that delivers immediately.",
        {"name": "Reena", "age": 35, "location": "Bangalore"},
        {"child_age": 4, "weight": 18},
        "AI-DRAFTED"
    ))

    # Write to dev and eval directories
    dev_dir = Path("data/scenarios/dev")
    eval_dir = Path("data/scenarios/eval")
    dev_dir.mkdir(parents=True, exist_ok=True)
    eval_dir.mkdir(parents=True, exist_ok=True)

    # First 5 go to dev
    for s in scenarios[:5]:
        with open(dev_dir / f"{s['id']}.json", 'w') as f:
            json.dump(s, f, indent=2)

    # Remaining 15 go to eval
    for s in scenarios[5:]:
        with open(eval_dir / f"{s['id']}.json", 'w') as f:
            json.dump(s, f, indent=2)

    print(f"Written {len(scenarios)} scenarios: 5 dev, {len(scenarios)-5} eval.")

if __name__ == '__main__':
    main()