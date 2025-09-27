# Raspberry Pi Integration Guide for Waste2Taste API

## Overview

This guide explains how to integrate Raspberry Pi sensors with the Waste2Taste API to automatically send food disposal data to Supabase for real-time analysis and AI-powered recommendations.

## Prerequisites

- Raspberry Pi with network connectivity
- Python 3.7+ installed on the Pi
- Supabase project configured with the API
- Food disposal sensors (weight sensors, cameras, etc.)

## Supabase Database Schema

The API expects data in the following Supabase table structure:

### Table: `food_disposal_data`

```sql
CREATE TABLE food_disposal_data (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    food_name TEXT NOT NULL,
    disposal_mass FLOAT NOT NULL,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    location TEXT,
    session_id TEXT
);

-- Add indexes for performance
CREATE INDEX idx_food_disposal_timestamp ON food_disposal_data(timestamp);
CREATE INDEX idx_food_disposal_location ON food_disposal_data(location);
CREATE INDEX idx_food_disposal_session ON food_disposal_data(session_id);
```

## API Endpoints for Data Submission

### 1. Store Single Disposal Record

**Endpoint:** `POST /store-disposal-data`

**Request Body:**
```json
{
    "food_name": "Pizza",
    "disposal_mass": 15.3,
    "location": "dining_hall_1",
    "session_id": "session_123"
}
```

### 2. Store Multiple Disposal Records (Bulk)

**Endpoint:** `POST /store-disposal-data`

**Request Body:**
```json
{
    "disposal_records": [
        {"food_name": "Pizza", "disposal_mass": 15.3},
        {"food_name": "Salad", "disposal_mass": 8.7},
        {"food_name": "Pasta", "disposal_mass": 12.1}
    ],
    "location": "dining_hall_1",
    "session_id": "session_123"
}
```

## Python Code Examples for Raspberry Pi

### 1. Basic Setup and Dependencies

```python
# requirements.txt for Raspberry Pi
requests==2.31.0
python-dotenv==1.0.0

# Install with: pip install -r requirements.txt
```

### 2. Simple Data Submission Script

```python
#!/usr/bin/env python3
"""
Simple script to send disposal data from Raspberry Pi to Waste2Taste API
"""

import requests
import json
import time
from datetime import datetime
import os
from typing import Optional

class DisposalDataSender:
    def __init__(self, api_base_url: str, location: str = None):
        self.api_base_url = api_base_url.rstrip('/')
        self.location = location or "dining_hall_pi"
        self.session_id = f"pi_session_{int(time.time())}"
        
    def send_single_disposal(self, food_name: str, disposal_mass: float) -> bool:
        """Send a single disposal measurement to the API"""
        url = f"{self.api_base_url}/store-disposal-data"
        
        data = {
            "food_name": food_name,
            "disposal_mass": disposal_mass,
            "location": self.location,
            "session_id": self.session_id
        }
        
        try:
            response = requests.post(
                url,
                json=data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ Successfully sent: {food_name} - {disposal_mass}")
                return True
            else:
                print(f"❌ Error {response.status_code}: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            return False
    
    def send_bulk_disposal(self, disposal_records: list) -> bool:
        """Send multiple disposal measurements in one request"""
        url = f"{self.api_base_url}/store-disposal-data"
        
        data = {
            "disposal_records": disposal_records,
            "location": self.location,
            "session_id": self.session_id
        }
        
        try:
            response = requests.post(
                url,
                json=data,
                headers={"Content-Type": "application/json"},
                timeout=15
            )
            
            if response.status_code == 200:
                print(f"✅ Successfully sent {len(disposal_records)} records")
                return True
            else:
                print(f"❌ Error {response.status_code}: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            return False

# Example usage
if __name__ == "__main__":
    # Configuration
    API_URL = "http://your-api-server:5001"  # Replace with your API server
    LOCATION = "dining_hall_north"           # Replace with your location ID
    
    sender = DisposalDataSender(API_URL, LOCATION)
    
    # Send single disposal
    sender.send_single_disposal("Chicken Curry", 25.3)
    
    # Send bulk disposal
    bulk_data = [
        {"food_name": "Pizza", "disposal_mass": 15.2},
        {"food_name": "Salad", "disposal_mass": 8.7},
        {"food_name": "Soup", "disposal_mass": 12.1}
    ]
    sender.send_bulk_disposal(bulk_data)
```

### 3. Advanced Script with Error Handling and Retry Logic

```python
#!/usr/bin/env python3
"""
Advanced Raspberry Pi script with error handling, retry logic, and offline buffering
"""

import requests
import json
import time
import os
import pickle
from datetime import datetime
from typing import List, Dict, Optional
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/waste2taste.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AdvancedDisposalSender:
    def __init__(self, api_base_url: str, location: str, buffer_file: str = "disposal_buffer.pkl"):
        self.api_base_url = api_base_url.rstrip('/')
        self.location = location
        self.buffer_file = buffer_file
        self.session_id = f"pi_{location}_{int(time.time())}"
        self.max_retries = 3
        self.retry_delay = 5  # seconds
        
    def load_buffer(self) -> List[Dict]:
        """Load buffered disposal records from disk"""
        try:
            if os.path.exists(self.buffer_file):
                with open(self.buffer_file, 'rb') as f:
                    return pickle.load(f)
        except Exception as e:
            logger.error(f"Error loading buffer: {e}")
        return []
    
    def save_buffer(self, records: List[Dict]):
        """Save disposal records to disk buffer"""
        try:
            with open(self.buffer_file, 'wb') as f:
                pickle.dump(records, f)
        except Exception as e:
            logger.error(f"Error saving buffer: {e}")
    
    def clear_buffer(self):
        """Clear the disk buffer"""
        try:
            if os.path.exists(self.buffer_file):
                os.remove(self.buffer_file)
        except Exception as e:
            logger.error(f"Error clearing buffer: {e}")
    
    def add_to_buffer(self, food_name: str, disposal_mass: float):
        """Add a disposal record to the buffer"""
        buffer = self.load_buffer()
        record = {
            "food_name": food_name,
            "disposal_mass": disposal_mass,
            "location": self.location,
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat()
        }
        buffer.append(record)
        self.save_buffer(buffer)
        logger.info(f"Added to buffer: {food_name} - {disposal_mass}")
    
    def send_with_retry(self, data: Dict) -> bool:
        """Send data with retry logic"""
        url = f"{self.api_base_url}/store-disposal-data"
        
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    url,
                    json=data,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                
                if response.status_code == 200:
                    return True
                else:
                    logger.warning(f"Attempt {attempt + 1} failed: HTTP {response.status_code}")
                    
            except requests.exceptions.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
            
            if attempt < self.max_retries - 1:
                time.sleep(self.retry_delay)
        
        return False
    
    def process_disposal(self, food_name: str, disposal_mass: float):
        """Process a disposal measurement with online/offline handling"""
        # First try to send directly
        data = {
            "food_name": food_name,
            "disposal_mass": disposal_mass,
            "location": self.location,
            "session_id": self.session_id
        }
        
        if self.send_with_retry(data):
            logger.info(f"✅ Sent directly: {food_name} - {disposal_mass}")
            
            # If successful, try to send any buffered data
            self.flush_buffer()
        else:
            # If failed, add to buffer
            logger.info(f"📋 Added to buffer: {food_name} - {disposal_mass}")
            self.add_to_buffer(food_name, disposal_mass)
    
    def flush_buffer(self):
        """Send all buffered disposal records"""
        buffer = self.load_buffer()
        
        if not buffer:
            return
        
        logger.info(f"Attempting to flush {len(buffer)} buffered records")
        
        # Prepare bulk data
        disposal_records = [
            {
                "food_name": record["food_name"],
                "disposal_mass": record["disposal_mass"]
            }
            for record in buffer
        ]
        
        data = {
            "disposal_records": disposal_records,
            "location": self.location,
            "session_id": self.session_id
        }
        
        if self.send_with_retry(data):
            logger.info(f"✅ Successfully flushed {len(buffer)} records")
            self.clear_buffer()
        else:
            logger.warning("❌ Failed to flush buffer - will retry later")

# Example sensor integration
class MockSensor:
    """Mock sensor for testing - replace with real sensor code"""
    def __init__(self):
        self.foods = ["Pizza", "Salad", "Pasta", "Chicken", "Soup", "Vegetables"]
    
    def get_disposal_reading(self):
        """Simulate getting a disposal reading from sensors"""
        import random
        food = random.choice(self.foods)
        mass = round(random.uniform(5.0, 30.0), 1)
        return food, mass

# Main monitoring loop
def main():
    # Configuration - adjust these for your setup
    API_URL = os.getenv("WASTE2TASTE_API_URL", "http://localhost:5001")
    LOCATION = os.getenv("DINING_HALL_LOCATION", "dining_hall_pi")
    
    sender = AdvancedDisposalSender(API_URL, LOCATION)
    sensor = MockSensor()  # Replace with your actual sensor class
    
    logger.info(f"Starting monitoring for location: {LOCATION}")
    logger.info(f"API URL: {API_URL}")
    
    try:
        while True:
            # Get sensor reading (replace this with your sensor logic)
            food_name, disposal_mass = sensor.get_disposal_reading()
            
            # Process the disposal
            sender.process_disposal(food_name, disposal_mass)
            
            # Wait before next reading
            time.sleep(30)  # Adjust frequency as needed
            
    except KeyboardInterrupt:
        logger.info("Monitoring stopped by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
```

## Environment Configuration

Create a `.env` file on your Raspberry Pi:

```bash
# Waste2Taste API Configuration
WASTE2TASTE_API_URL=http://your-api-server:5001
DINING_HALL_LOCATION=dining_hall_north

# Optional: If using direct Supabase access
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
```

## Hardware Integration Tips

### Weight Sensors
```python
# Example with HX711 load cell amplifier
import RPi.GPIO as GPIO
from hx711 import HX711

def setup_weight_sensor():
    hx = HX711(dout_pin=21, pd_sck_pin=20)
    hx.reset()
    hx.tare()  # Zero the scale
    return hx

def read_weight(hx):
    weight = hx.get_weight_mean(5)  # Average of 5 readings
    return max(0, weight)  # Ensure non-negative
```

### Camera Integration (for food identification)
```python
# Example with OpenCV and PiCamera
import cv2
import io
from picamera import PiCamera

def capture_food_image():
    camera = PiCamera()
    stream = io.BytesIO()
    camera.capture(stream, format='jpeg')
    stream.seek(0)
    return stream.getvalue()

# You would then send this image to your AI food recognition service
```

## Testing and Debugging

### Test API Connection
```bash
# Test from command line
curl -X POST http://your-api-server:5001/store-disposal-data \
  -H "Content-Type: application/json" \
  -d '{
    "food_name": "Test Pizza",
    "disposal_mass": 15.5,
    "location": "test_location"
  }'
```

### Monitor Logs
```bash
# View real-time logs
tail -f /var/log/waste2taste.log

# Check system status
systemctl status waste2taste
```

## Deployment as a Service

Create a systemd service file `/etc/systemd/system/waste2taste.service`:

```ini
[Unit]
Description=Waste2Taste Food Disposal Monitor
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/waste2taste
ExecStart=/usr/bin/python3 /home/pi/waste2taste/monitor.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl enable waste2taste
sudo systemctl start waste2taste
```

## Troubleshooting

### Common Issues

1. **Network connectivity**: Ensure Pi can reach the API server
2. **Authentication**: Check if API requires authentication
3. **Data format**: Verify JSON structure matches API expectations
4. **Sensor calibration**: Ensure weight sensors are properly calibrated
5. **Storage space**: Monitor disk usage for buffer files

### Debug Mode
Add debug logging to your scripts:
```python
logging.getLogger().setLevel(logging.DEBUG)
```

## Security Considerations

1. **Network Security**: Use HTTPS in production
2. **API Keys**: Store sensitive keys in environment variables
3. **Data Validation**: Validate sensor data before sending
4. **Rate Limiting**: Implement reasonable delays between requests
5. **Error Handling**: Don't expose sensitive information in error messages

## Support

If you encounter issues:
1. Check the API server logs
2. Verify Supabase table structure
3. Test network connectivity
4. Review Raspberry Pi system logs
5. Contact the development team with detailed error messages