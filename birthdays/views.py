import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from scipy.stats import chisquare
from django.http import JsonResponse
from django.shortcuts import render
import re
import os

CSV_FILE = 'birthday_app/data.csv'

def load_csv():
    if not os.path.exists(CSV_FILE):
        pd.DataFrame(columns=["name", "dob", "email"]).to_csv(CSV_FILE, index=False)
    return pd.read_csv(CSV_FILE)


def save_csv(df):
    df.to_csv(CSV_FILE, index=False)


# Age calculation
def calculate_age(dob_str):
    dob = datetime.strptime(dob_str, "%Y-%m-%d")
    today = datetime.now()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))



def home_page(request):
    df = load_csv()
    df["age"] = df["dob"].apply(calculate_age)
    records = df.to_dict(orient="records")
    return render(request, "home.html", {"records": records})



def get_records(request):
    df = load_csv()
    df["age"] = df["dob"].apply(calculate_age)
    return JsonResponse({"records": df.to_dict(orient="records")})



def add_record(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)

    name = request.POST.get("name")
    dob = request.POST.get("dob")
    email = request.POST.get("email")

   
    if not name or not dob or not email:
        return JsonResponse({"error": "All fields are required"}, status=400)

    
    try:
        datetime.strptime(dob, "%Y-%m-%d")
    except:
        return JsonResponse({"error": "DOB must be in YYYY-MM-DD format"}, status=400)

    
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return JsonResponse({"error": "Invalid email format"}, status=400)

    df = load_csv()
    df.loc[len(df)] = [name, dob, email]
    save_csv(df)

    return JsonResponse({"message": "Record added successfully"})

def analytics(request):
    df = load_csv()
    df["age"] = df["dob"].apply(calculate_age)

    ages = df["age"].values

    mean_age = np.mean(ages)
    median_age = np.median(ages)
    std_dev = np.std(ages)

    df["month"] = pd.to_datetime(df["dob"]).dt.month
    month_counts = df["month"].value_counts().reindex(range(1, 13), fill_value=0)

    chi_stat, p_value = chisquare(month_counts)

    return JsonResponse({
        "mean_age": round(float(mean_age), 2),
        "median_age": round(float(median_age), 2),
        "std_dev": round(float(std_dev), 2),
        "chi_square_p_value": round(float(p_value), 4)
    })


def monthly_count(request):
    df = load_csv()
    df["month"] = pd.to_datetime(df["dob"]).dt.month
    month_counts = df["month"].value_counts().sort_index().to_dict()

    return JsonResponse({"monthly_birthdays": month_counts})


def upcoming_birthdays(request):
    df = load_csv()

    today = datetime.now()
    next_week = today + timedelta(days=7)

    upcoming = []

    for _, row in df.iterrows():
        dob = datetime.strptime(row["dob"], "%Y-%m-%d")
        birthday_this_year = dob.replace(year=today.year)


        if birthday_this_year < today:
            birthday_this_year = birthday_this_year.replace(year=today.year + 1)

        if today <= birthday_this_year <= next_week:
            days_left = (birthday_this_year - today).days
            upcoming.append({
                "name": row["name"],
                "dob": row["dob"],
                "email": row["email"],
                "days_left": days_left
            })

    return JsonResponse({"upcoming_birthdays": upcoming})

def delete_record(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=400)

    email = request.POST.get("email")

    df = load_csv()

    df = df[df["email"] != email]   # remove row
    save_csv(df)

    return JsonResponse({"message": "Record deleted"})

