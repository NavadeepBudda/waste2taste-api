# 🚀 Simple Guide: How to Send Data to Supabase for Waste2Taste API

## Overview for Teammates

This guide shows you **exactly how to send food disposal data** from your Raspberry Pi or any device to our Supabase database, which then feeds into our AI analysis API.

**The Flow:**
```
Your Device → Supabase Database → Waste2Taste API → AI Recommendations
```

---

## 📊 What Data Format Do We Need?

Our API needs just **2 pieces of information** for each food disposal:

| Field | Type | Required | Example |
|-------|------|----------|---------|
| `food_name` | Text | ✅ Yes | "Pizza", "Chicken Curry", "Vegetable Soup" |
| `disposal_mass` | Number | ✅ Yes | 15.3, 22.7, 8.5 (in grams or your preferred unit) |

**Optional fields:**
- `location` - Where the disposal happened ("dining_hall_north", "cafeteria_2")
- `session_id` - Group related measurements ("lunch_session_1", "dinner_batch_3")

---

## 🎯 Three Ways to Send Data

### Method 1: Direct API Call (Easiest)
Send data directly to our API, which stores it in Supabase automatically.

### Method 2: Python Script (Recommended)
Use our pre-made Python script for reliable data transmission.

### Method 3: Direct Supabase Insert (Advanced)
Insert directly into Supabase if you prefer database access.

---

## 🔧 Method 1: Direct API Call

### Single Food Item
```bash
curl -X POST http://localhost:5001/store-disposal-data \
  -H "Content-Type: application/json" \
  -d '{
    "food_name": "Pizza",
    "disposal_mass": 25.3
  }'
```

### Multiple Food Items at Once
```bash
curl -X POST http://localhost:5001/store-disposal-data \
  -H "Content-Type: application/json" \
  -d '{
    "disposal_records": [
      {"food_name": "Pizza", "disposal_mass": 25.3},
      {"food_name": "Salad", "disposal_mass": 8.7},
      {"food_name": "Pasta", "disposal_mass": 15.2}
    ],
    "location": "dining_hall_1"
  }'
```

---

## 🐍 Method 2: Python Script (Copy & Use This)

### Simple Version
Save this as `send_disposal_data.py`:

```python
import requests
import json

# Configuration - CHANGE THESE FOR YOUR SETUP
API_URL = "http://localhost:5001"  # Change to your API server address
LOCATION = "your_device_name"      # Change to identify your device/location

def send_food_disposal(food_name, disposal_mass):
    """Send a single food disposal measurement"""
    
    url = f"{API_URL}/store-disposal-data"
    data = {
        "food_name": food_name,
        "disposal_mass": disposal_mass,
        "location": LOCATION
    }
    
    try:
        response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            print(f"✅ SUCCESS: Sent {food_name} - {disposal_mass}g")
            return True
        else:
            print(f"❌ ERROR: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ NETWORK ERROR: {e}")
        return False

# Example usage:
if __name__ == "__main__":
    # Send individual measurements
    send_food_disposal("Pizza", 25.3)
    send_food_disposal("Chicken Curry", 18.7)
    send_food_disposal("Vegetable Soup", 12.1)
```

### Run it:
```bash
pip install requests
python send_disposal_data.py
```

### Advanced Version with Error Handling
Save this as `advanced_sender.py`:

```python
import requests
import json
import time
from datetime import datetime

class DisposalSender:
    def __init__(self, api_url, location_name):
        self.api_url = api_url.rstrip('/')
        self.location = location_name
        
    def send_single(self, food_name, disposal_mass):
        """Send one food disposal measurement"""
        url = f"{self.api_url}/store-disposal-data"
        
        data = {
            "food_name": food_name,
            "disposal_mass": disposal_mass,
            "location": self.location,
            "session_id": f"session_{int(time.time())}"
        }
        
        try:
            response = requests.post(url, json=data, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ {datetime.now().strftime('%H:%M:%S')} - Sent: {food_name} ({disposal_mass}g)")
                return True
            else:
                print(f"❌ Error {response.status_code}: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            return False
    
    def send_multiple(self, disposal_list):
        """Send multiple disposal measurements at once"""
        url = f"{self.api_url}/store-disposal-data"
        
        data = {
            "disposal_records": disposal_list,
            "location": self.location,
            "session_id": f"batch_{int(time.time())}"
        }
        
        try:
            response = requests.post(url, json=data, timeout=15)
            
            if response.status_code == 200:
                print(f"✅ Sent {len(disposal_list)} items successfully")
                return True
            else:
                print(f"❌ Error {response.status_code}: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            return False

# Example usage:
if __name__ == "__main__":
    # Setup
    sender = DisposalSender(
        api_url="http://localhost:5001",    # Change this to your API server
        location_name="raspberry_pi_north"  # Change this to your device name
    )
    
    # Send single items
    sender.send_single("Pizza", 25.3)
    sender.send_single("Salad", 8.7)
    
    # Or send multiple at once (more efficient)
    bulk_data = [
        {"food_name": "Pizza", "disposal_mass": 25.3},
        {"food_name": "Salad", "disposal_mass": 8.7},
        {"food_name": "Pasta", "disposal_mass": 15.2}
    ]
    sender.send_multiple(bulk_data)
```

---

## 🧪 How to Test Your Setup

### 1. Test if API is running:
```bash
curl http://localhost:5001/health
```
**Expected response:** `{"status": "healthy", ...}`

### 2. Test sending data:
```bash
curl -X POST http://localhost:5001/store-disposal-data \
  -H "Content-Type: application/json" \
  -d '{"food_name": "Test Pizza", "disposal_mass": 15.5}'
```
**Expected response:** `{"status": "success", ...}`

### 3. Test the analysis:
```bash
curl -X POST http://localhost:5001/analyze-food-data-auto \
  -H "Content-Type: application/json" \
  -d '{"hours_back": 1}'
```
**Expected response:** Analysis results with your test data

---

## 📋 Integration Checklist for Your Code

- [ ] **Can your device detect food disposal?** (weight sensor, camera, etc.)
- [ ] **Can you identify the food name?** (manual input, AI recognition, etc.)
- [ ] **Can you measure disposal mass?** (weight in grams, ounces, etc.)
- [ ] **Do you have network connectivity?** (WiFi, ethernet)
- [ ] **Can you make HTTP requests?** (curl, requests library, etc.)

### Minimum Integration Code:
```python
import requests

def send_to_api(food_name, disposal_mass):
    requests.post(
        "http://YOUR_API_SERVER:5001/store-disposal-data",
        json={
            "food_name": food_name,
            "disposal_mass": disposal_mass
        }
    )

# Use it like this:
send_to_api("Pizza", 25.3)
```

---

## 🔧 Common Integration Patterns

### Pattern 1: Real-time (Send immediately)
```python
# When disposal is detected
food_name = detect_food()        # Your food detection code
mass = measure_weight()          # Your weight measurement code
send_to_api(food_name, mass)     # Send immediately
```

### Pattern 2: Batch (Collect then send)
```python
disposal_buffer = []

# Collect measurements
disposal_buffer.append({"food_name": "Pizza", "disposal_mass": 25.3})
disposal_buffer.append({"food_name": "Salad", "disposal_mass": 8.7})

# Send every 10 measurements or every hour
if len(disposal_buffer) >= 10:
    send_multiple(disposal_buffer)
    disposal_buffer = []
```

### Pattern 3: Scheduled (Send on timer)
```python
import time

while True:
    # Collect data for 5 minutes
    data = collect_disposal_data()
    
    # Send batch
    if data:
        send_multiple(data)
    
    # Wait 5 minutes
    time.sleep(300)
```

---

## 🚨 Troubleshooting

### Problem: "Connection refused" or "Network error"
**Solution:** Check if the API server is running on the correct IP address and port.

### Problem: "HTTP 400" error
**Solution:** Check your JSON format. Make sure `food_name` and `disposal_mass` are included.

### Problem: "HTTP 500" error
**Solution:** Check the API server logs. Might be a database connection issue.

### Problem: Data not appearing in analysis
**Solution:** 
1. Check Supabase dashboard to see if data was stored
2. Try analysis with `"hours_back": 24` to get more data
3. Make sure you're using the auto-fetch mode in the web interface

---

## 📞 Getting Help

### Quick Debug Commands:
```bash
# Check API health
curl http://localhost:5001/health

# Check what data is in Supabase (via API)
curl -X POST http://localhost:5001/analyze-food-data-auto \
  -H "Content-Type: application/json" \
  -d '{"hours_back": 24}'

# Test data storage
curl -X POST http://localhost:5001/store-disposal-data \
  -H "Content-Type: application/json" \
  -d '{"food_name": "Debug Test", "disposal_mass": 99.9}'
```

### Contact Info:
- **API Issues:** Check server logs and console output
- **Data Issues:** Check Supabase dashboard → Table Editor → `food_disposal_data`
- **Integration Issues:** Use the Python examples above as reference

---

## 📈 Success Metrics

You'll know it's working when:
- ✅ API returns `{"status": "success"}` for data storage
- ✅ Data appears in Supabase dashboard
- ✅ Auto-fetch analysis includes your disposal data
- ✅ AI generates recommendations based on your data

**That's it!** Your disposal data will now automatically flow into our AI analysis system. 🎉