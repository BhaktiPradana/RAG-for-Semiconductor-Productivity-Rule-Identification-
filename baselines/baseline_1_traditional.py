import re

def extract_numbers(text):
    """Ekstraksi angka dari teks menggunakan Regular Expression."""
    numbers = re.findall(r'\$?\d+(?:\.\d+)?', text)
    numbers = [float(n.replace('$', '')) for n in numbers]
    return numbers

def classify_and_calculate(title, desc):
    """Klasifikasi menggunakan Keyword Heuristics dan kalkulasi statis untuk 12 Rules."""
    text = (title + " " + desc).lower()
    numbers = extract_numbers(desc)
    category = "Unknown"
    saving = 0.0

    # Rule 4: Outsourcing (check before Insourcing since outsourcing descriptions often mention in-house costs)
    if "outsourc" in text:
        category = "Outsourcing"
        if len(numbers) >= 3:
            inhouse_cost, vendor_price, volume = numbers[0], numbers[1], numbers[2]
            saving = (inhouse_cost - vendor_price) * volume

    # Rule 3: Insourcing
    elif "insourc" in text or "in-house" in text or "inhouse" in text:
        category = "Insourcing"
        if len(numbers) >= 3:
            buy_price, internal_cost, volume = numbers[0], numbers[1], numbers[2]
            if "monthly" in text:
                volume *= 12
            saving = (buy_price - internal_cost) * volume

    # Rule 5: Product Transfer
    elif "transfer" in text or "relocat" in text:
        category = "Product Transfer"
        if len(numbers) >= 2:
            saving = numbers[0] - numbers[1]

    # Rule 6: Inventory Reduction
    elif "inventory" in text or "dos" in text or "days of supply" in text:
        category = "Inventory Reduction"
        if len(numbers) >= 3:
            old_dos, new_dos, daily_cogs = numbers[0], numbers[1], numbers[2]
            saving = (old_dos - new_dos) * daily_cogs

    # Rule 10: Warranty cost reduction
    elif "warranty" in text or "doa" in text or "rework" in text:
        category = "Warranty cost reduction"
        if len(numbers) >= 3:
            saving = (numbers[0] - numbers[1]) * numbers[2]

    # Rule 11: Product Yield% and Scrap Reduction
    elif "yield" in text or "scrap" in text:
        category = "Product Yield% and Scrap Reduction"
        if len(numbers) >= 3:
            old_val, new_val, volume = numbers[0], numbers[1], numbers[2]
            if old_val > 1 and new_val > 1 and old_val <= 100:
                y_old, y_new = old_val / 100.0, new_val / 100.0
                cost = numbers[3] if len(numbers) >= 4 else 1.0
                saving = ((1.0 / y_old) - (1.0 / y_new)) * volume * cost
            else:
                saving = abs(old_val - new_val) * volume

    # Rule 12: Overhead Savings
    elif "overhead" in text or "lease" in text or "kwh" in text or "utility" in text or "solar" in text or "electricity" in text:
        category = "Overhead Savings"
        if len(numbers) >= 2:
            saving = numbers[0] - numbers[1]

    # Rule 2: Logistics Savings
    elif "freight" in text or "courier" in text or "shipment" in text or "logistic" in text:
        category = "Logistics Savings"
        if len(numbers) >= 3:
            old_rate, new_rate, units = numbers[0], numbers[1], numbers[2]
            saving = (old_rate - new_rate) * units

    # Rule 8: OEE Improvement
    elif "oee" in text or "bottleneck" in text or "uptime" in text:
        category = "OEE Improvement"
        if len(numbers) >= 3:
            curr_qty, base_qty, margin = numbers[0], numbers[1], numbers[2]
            saving = (curr_qty - base_qty) * margin

    # Rule 1: Deflation
    elif "deflation" in text or ("vendor" in text and "price" in text) or "negotiat" in text:
        category = "Deflation"
        if len(numbers) >= 3:
            old_price, new_price, volume = numbers[0], numbers[1], numbers[2]
            saving = (old_price - new_price) * volume

    # Rule 9: Value Engineering (material, epoxy, blade, redesign, consumption)
    elif "value eng" in text or "redesign" in text or "material" in text or "blade" in text or "epoxy" in text or "dispens" in text:
        category = "Value Engineering"
        if len(numbers) >= 3:
            old_val, new_val, volume = numbers[0], numbers[1], numbers[2]
            saving = (old_val - new_val) * volume

    # Rule 7: Labor Efficiency
    elif "labor" in text or "touch time" in text or "cycle time" in text or "dl " in text or "hr/" in text or "automate" in text:
        category = "Labor Efficiency"
        if len(numbers) >= 4:
            old_time, new_time, volume, rate = numbers[0], numbers[1], numbers[2], numbers[3]
            saving = (old_time - new_time) * volume * rate
        elif len(numbers) >= 3:
            old_time, new_time, volume = numbers[0], numbers[1], numbers[2]
            saving = (old_time - new_time) * volume

    return category, saving

def run_baseline_1(data):
    results = []
    for item in data:
        cat, saving = classify_and_calculate(item['title'], item['description'])
        results.append({
            'id': item['id'],
            'predicted_category': cat,
            'predicted_saving': saving
        })
    return results
