# Findry (Finetray Expense AI)

A lightweight Python prototype demonstrating expense categorization, recurring subscription detection, and smart spending insights.

## Overview
This repository contains the prototype implementation and documentation for the Finetray Expense AI system:
- **`finetray_expense_ai.py`**: Core Python implementation using only the Python standard library.
- **`one_page_explanation.txt`**: One-page architecture and design explanation.

---

## Features

### 1. Expense Categorization
Categorizes SMS / transaction text using rule-based merchant and keyword mapping:
- **Food**: Swiggy, Zomato, Restaurant, Domino's, Pizza, Cafe, etc.
- **Entertainment**: Netflix, Spotify, Prime Video, Hotstar, YouTube Premium, etc.
- **Travel**: Uber, Ola, Rapido, Train, Flight, Fuel, etc.
- **Bills**: Airtel, Jio, Electricity, Water Bill, Broadband, etc.
- **Shopping**: Amazon, Flipkart, Myntra, etc.
- **Housing**: Rent, Landlord
- **Fitness / Health**: Gym, Pharmacy, Hospital, Doctor
- **Fallback**: Other

### 2. Subscription Detection
Groups transactions by recognized merchants and detects recurring billing cycles:
- Identifies monthly payment cadences (gaps typically between 20–40 days).
- Computes estimated monthly amount from transaction averages.
- Predicts next scheduled payment date.

### 3. Smart Insights
Generates actionable financial insights from spending history:
- Month-over-month category spending changes (e.g., Food spending variance).
- Total estimated monthly recurring subscription commitments.
- Flags subscriptions that may be inactive or require review (last payment > 45 days ago).

---

## Getting Started

### Prerequisites
- Python 3.8+ (zero external dependencies required)

### Run the Demo
```bash
python finetray_expense_ai.py
```
