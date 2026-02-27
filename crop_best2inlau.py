import streamlit as st
import requests
from PIL import Image
import base64
import random
import time
import json

# ======================
# CONFIGURATION
# ======================
API_KEY = "YOUR_API_KEY_HERE"

IDENTIFICATION_URL = "https://api.plant.id/v3/identification"
HEALTH_ASSESSMENT_URL = "https://api.plant.id/v3/health_assessment"

MAX_RETRIES = 3
RETRY_DELAY = 2

# ======================
# LANGUAGE TEXTS
# ======================
texts = {
    "English": {
        "title": "🌾 Farmer AI Assistant (India)",
        "location": "📍 Enter Your Location",
        "state": "Select State",
        "district": "Enter District",
        "land": "Land Area (acres)",
        "soil_section": "🌱 Soil Based Crop Recommendation",
        "soil": "Select Soil Type",
        "season": "Select Season",
        "suggest": "Suggest Crops",
        "market_section": "📊 Mandi Price & Profit Analysis",
        "crop_select": "Select Crop",
        "profit": "Calculate Profit",
        "health_section": "🦠 Crop Health Detection",
        "upload": "Upload Leaf Image",
        "analyze": "Analyze Crop",
        "healthy": "Plant appears healthy!"
    },
    "Hindi": {
        "title": "🌾 किसान एआई सहायक (भारत)",
        "location": "📍 अपना स्थान दर्ज करें",
        "state": "राज्य चुनें",
        "district": "जिला दर्ज करें",
        "land": "भूमि क्षेत्र (एकड़)",
        "soil_section": "🌱 मिट्टी आधारित फसल सुझाव",
        "soil": "मिट्टी का प्रकार चुनें",
        "season": "मौसम चुनें",
        "suggest": "फसल सुझाएं",
        "market_section": "📊 मंडी मूल्य और लाभ विश्लेषण",
        "crop_select": "फसल चुनें",
        "profit": "लाभ की गणना करें",
        "health_section": "🦠 फसल स्वास्थ्य जांच",
        "upload": "पत्ती की फोटो अपलोड करें",
        "analyze": "फसल का विश्लेषण करें",
        "healthy": "फसल स्वस्थ है!"
    },
    "Telugu": {
        "title": "🌾 రైతు ఏఐ సహాయకుడు (భారత్)",
        "location": "📍 మీ ప్రాంతాన్ని నమోదు చేయండి",
        "state": "రాష్ట్రాన్ని ఎంచుకోండి",
        "district": "జిల్లా నమోదు చేయండి",
        "land": "భూమి విస్తీర్ణం (ఎకరాలు)",
        "soil_section": "🌱 మట్టి ఆధారిత పంట సూచనలు",
        "soil": "మట్టి రకం ఎంచుకోండి",
        "season": "కాలాన్ని ఎంచుకోండి",
        "suggest": "పంటలు సూచించండి",
        "market_section": "📊 మార్కెట్ ధర & లాభ విశ్లేషణ",
        "crop_select": "పంటను ఎంచుకోండి",
        "profit": "లాభాన్ని లెక్కించండి",
        "health_section": "🦠 పంట ఆరోగ్య పరీక్ష",
        "upload": "ఆకు ఫోటో అప్లోడ్ చేయండి",
        "analyze": "పంటను విశ్లేషించండి",
        "healthy": "పంట ఆరోగ్యంగా ఉంది!"
    }
}

# ======================
# INDIAN STATES
# ======================
INDIAN_STATES = [
    "Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh",
    "Goa","Gujarat","Haryana","Himachal Pradesh","Jharkhand",
    "Karnataka","Kerala","Madhya Pradesh","Maharashtra","Manipur",
    "Meghalaya","Mizoram","Nagaland","Odisha","Punjab",
    "Rajasthan","Sikkim","Tamil Nadu","Telangana","Tripura",
    "Uttar Pradesh","Uttarakhand","West Bengal"
]

# ======================
# AGRICULTURE DATA
# ======================
YIELD = {"Rice":30,"Wheat":28,"Maize":25,"Groundnut":18,"Potato":200}
COST = {"Rice":25000,"Wheat":20000,"Maize":18000,"Groundnut":16000,"Potato":22000}
WATER = {"Rice":"High","Wheat":"Medium","Maize":"Medium","Groundnut":"Low","Potato":"Medium"}
PRICE_RANGE = {"Rice":(2000,2500),"Wheat":(1900,2300),"Maize":(1700,2100),"Groundnut":(4500,5500),"Potato":(1000,1500)}

def mandi_price(crop):
    low, high = PRICE_RANGE[crop]
    return random.randint(low, high)

def recommend(soil, season):
    data = {
        "Sandy":{"Rainy":["Groundnut"],"Winter":["Wheat"],"Summer":["Watermelon"]},
        "Loamy":{"Rainy":["Rice"],"Winter":["Wheat","Potato"],"Summer":["Vegetables"]},
        "Clay":{"Rainy":["Rice"],"Winter":["Wheat"],"Summer":["Cotton"]}
    }
    return data.get(soil,{}).get(season,["Rice"])

# ======================
# ORIGINAL FULL HEALTH DETECTION
# ======================
def detect_plant(image_file):

    image_file.seek(0)
    image_bytes = image_file.read()

    encoded_image = base64.b64encode(image_bytes).decode("utf-8")

    headers = {
        "Api-Key": API_KEY,
        "Content-Type": "application/json"
    }

    payload = {"images": [encoded_image]}
    params = {"details": "common_names,url,taxonomy,wiki_description"}

    results = {}

    for attempt in range(MAX_RETRIES):
        try:
            response = requests.post(
                IDENTIFICATION_URL,
                headers=headers,
                json=payload,
                params=params,
                timeout=30
            )

            if response.status_code in [200,201]:
                results['identification'] = response.json()
                break
        except:
            time.sleep(RETRY_DELAY)

    # Health Assessment
    try:
        health_response = requests.post(
            HEALTH_ASSESSMENT_URL,
            headers=headers,
            json=payload,
            timeout=30
        )
        if health_response.status_code in [200,201]:
            results['health'] = health_response.json()
    except:
        pass

    return results

# ======================
# UI
# ======================
st.set_page_config(page_title="Farmer AI India", page_icon="🌾")

col1,col2 = st.columns([6,1])
with col2:
    language = st.selectbox("🌐",["English","Hindi","Telugu"])

t = texts[language]

st.title(t["title"])

# LOCATION
st.header(t["location"])
state = st.selectbox(t["state"], INDIAN_STATES)
district = st.text_input(t["district"])
land = st.number_input(t["land"], min_value=0.1)

# SOIL
st.header(t["soil_section"])
soil = st.selectbox(t["soil"],["Sandy","Loamy","Clay"])
season = st.selectbox(t["season"],["Rainy","Winter","Summer"])

if st.button(t["suggest"]):
    crops = recommend(soil,season)
    for c in crops:
        st.success(c)

# MARKET
st.header(t["market_section"])
crop = st.selectbox(t["crop_select"], list(YIELD.keys()))

if st.button(t["profit"]):
    price = mandi_price(crop)
    total_yield = YIELD[crop]*land
    income = total_yield*price
    profit = income-(COST[crop]*land)

    st.write(f"📍 {district}, {state}")
    st.write(f"₹ {price} per quintal")
    st.write(f"🌾 Yield: {total_yield} quintals")
    st.write(f"💰 Income: ₹{income}")
    st.write(f"💵 Profit: ₹{profit}")
    st.write(f"💧 Water Need: {WATER[crop]}")

# HEALTH
st.header(t["health_section"])
file = st.file_uploader(t["upload"], type=["jpg","jpeg","png"])

if file:
    img = Image.open(file)
    st.image(img,use_container_width=True)

    if st.button(t["analyze"]):
        if API_KEY=="YOUR_API_KEY_HERE":
            st.error("Add API Key")
        else:
            result = detect_plant(file)

            identification = result.get("identification", {})
            suggestions = identification.get("result", {}).get("classification", {}).get("suggestions", [])

            if suggestions:
                st.subheader("Plant Identification")
                for plant in suggestions[:3]:
                    name = plant.get("name","Unknown")
                    prob = plant.get("probability",0)
                    st.write(f"{name} - {prob*100:.2f}%")
            else:
                st.success(t["healthy"])