# 🍽️ Waste2Taste API

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)](https://flask.palletsprojects.com/)
[![Snowflake](https://img.shields.io/badge/Snowflake-AI%20Powered-blue.svg)](https://www.snowflake.com/)

The **Waste2Taste API** is a Python backend service that analyzes dining hall food disposal data and uses **Snowflake's Cortex AI** to generate intelligent recipe recommendations, transforming food waste into improved taste experiences for students.

## 🎯 Waste2Taste Project Overview

Waste2Taste transforms food waste into better taste experiences for university students. Our API helps dining halls improve food quality by:
- **Analyzing disposal data** to identify most disliked foods (highest disposal mass = most disliked)
- **Using AI to generate alternatives** with similar ingredients but better cooking techniques
- **Providing actionable recommendations** that chefs can actually implement
- **Tracking trends** to monitor improvement over time

**Real Impact:** Instead of just reducing food waste, Waste2Taste is making dining hall food better for everyone!

## Features

- **Food Disposal Analysis**: Ranks foods by disposal mass to identify most disliked items
- **AI-Powered Recommendations**: Uses Snowflake's Cortex AI to generate alternative recipes
- **Ingredient Similarity**: Suggests alternatives using similar base ingredients
- **Practical Improvements**: Focuses on cooking techniques and flavors that appeal to students
- **RESTful API**: Easy integration for other systems
- **Data Persistence**: Stores analysis results in Snowflake for tracking trends

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Food Data     │───▶│   Flask API      │───▶│   Snowflake     │
│   (Input)       │    │                  │    │   Database      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │                          │
                              ▼                          ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │  Food Analyzer   │    │ Snowflake AI    │
                       │  (Ranking)       │    │ (Cortex)        │
                       └──────────────────┘    └─────────────────┘
                              │                          │
                              ▼                          ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │    Results       │◀───│  Recipe         │
                       │   (JSON API)     │    │ Recommender     │
                       └──────────────────┘    └─────────────────┘
```

## 🚀 Quick Start for Teammates

### 1. **Clone the Repository**
```bash
git clone <your-repo-url>
cd waste2taste-api
```

### 2. **Set Up Your Environment**

**Prerequisites:**
- Python 3.8+ ([Download here](https://www.python.org/downloads/))
- Snowflake account with Cortex AI enabled

**Install dependencies:**
```bash
pip install -r requirements.txt
```

### 3. **Configure Snowflake Connection**

1. **Copy the environment template:**
   ```bash
   cp .env.example .env
   ```

2. **Get your Snowflake credentials:**
   - **Account identifier**: Found in your Snowflake URL (`https://YOUR_ACCOUNT.snowflake.com`)
   - **Username/Password**: Your Snowflake login credentials
   - **Warehouse**: Use existing or create one (e.g., `COMPUTE_WH`)

3. **Edit `.env` file:**
   ```env
   SNOWFLAKE_ACCOUNT=your_account_identifier
   SNOWFLAKE_USER=your_username
   SNOWFLAKE_PASSWORD=your_password
   SNOWFLAKE_DATABASE=WASTE2TASTE_DB
   SNOWFLAKE_SCHEMA=PUBLIC
   SNOWFLAKE_WAREHOUSE=COMPUTE_WH
   SNOWFLAKE_ROLE=ACCOUNTADMIN
   ```

### 4. **Start the API**
```bash
python app.py
```

You should see:
```
* Running on http://127.0.0.1:5001
✓ Snowflake connection successful!
✓ All services initialized successfully
```

### 5. **Test the API**

**Option A: Use the Web Interface (Easiest)**
- Open `food_recommendation_ui.html` in your browser
- Click "Load Sample Data" 
- Click "Analyze Food Data"

**Option B: Use curl**
```bash
curl -X POST http://localhost:5001/analyze-food-data \
  -H "Content-Type: application/json" \
  -d '{
    "food_data": [
      {"food_name": "Soggy Pizza", "disposal_mass": 15.2},
      {"food_name": "Dry Chicken", "disposal_mass": 6.3}
    ]
  }'
```

## 🔧 Setup Troubleshooting

### Snowflake Connection Issues:
1. **Verify account identifier format:** Should be like `ABC12345.us-east-1`
2. **Check warehouse is running:** In Snowflake web UI
3. **Test Cortex AI availability:**
   ```sql
   SELECT SNOWFLAKE.CORTEX.COMPLETE('mixtral-8x7b', 'Hello') as test;
   ```

### Common Fixes:
- **Port already in use:** Change port in `app.py` (line 255)
- **Permission errors:** Ensure your Snowflake role has CREATE permissions
- **Package conflicts:** Use a virtual environment:
  ```bash
  python -m venv venv
  source venv/bin/activate  # On Windows: venv\Scripts\activate
  pip install -r requirements.txt
  ```

## 📖 API Usage Guide

### For Data Collection Teams

Send your food disposal data to get AI-powered recommendations:

```bash
curl -X POST http://localhost:5001/analyze-food-data \
  -H "Content-Type: application/json" \
  -d '{
    "food_data": [
      {"food_name": "Soggy Pizza", "disposal_mass": 25.3},
      {"food_name": "Dry Chicken", "disposal_mass": 12.1}
    ],
    "top_n_recommendations": 5
  }'
```

*Note: Higher disposal mass = more disliked food*

### For Dining Hall Staff

Use the web interface (`food_recommendation_ui.html`) to:
- Upload disposal data
- View AI recommendations
- Get cooking improvement tips
- See popularity predictions

## 🛠️ API Endpoints

#### 1. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-20T10:30:00",
  "service": "Waste2Taste API"
}
```

#### 2. Analyze Food Data (Main Endpoint)
```http
POST /analyze-food-data
Content-Type: application/json
```

**Request Body:**
```json
{
  "food_data": [
    {
      "food_name": "Overcooked Broccoli",
      "disposal_mass": 15.2
    },
    {
      "food_name": "Bland Chicken Breast", 
      "disposal_mass": 8.7
    },
    {
      "food_name": "Dry Meatloaf",
      "disposal_mass": 6.3
    }
  ],
  "top_n_recommendations": 5
}
```

**Response:**
```json
{
  "status": "success",
  "timestamp": "2024-01-20T10:30:00",
  "analysis_summary": {
    "total_foods_analyzed": 10,
    "most_disliked_count": 5,
    "recommendations_generated": 5
  },
  "most_disliked_foods": [
    {
      "food_name": "Dry Meatloaf",
      "disposal_mass": 6.3,
      "rank": 1,
      "alternative_recipes": [
        {
          "recipe_name": "Herb-Crusted Glazed Meatloaf",
          "similar_ingredients": ["ground beef", "breadcrumbs", "eggs", "onions"],
          "improvements": "Add vegetables for moisture, use herb crust, glaze with ketchup-brown sugar mixture",
          "estimated_popularity": 8.5
        }
      ]
    }
  ],
  "insights": {
    "analysis_timestamp": "2024-01-20T10:30:00",
    "total_foods_analyzed": 10,
    "most_disliked_foods": ["Dry Meatloaf", "Bland Chicken"],
    "disposal_statistics": {
      "average_disposal_mass": 9.2,
      "total_disposal_mass": 92.0
    }
  }
}
```

#### 3. Get Stored Recommendations
```http
GET /get-recommendations?limit=10
```

#### 4. Get Cooking Tips
```http
GET /cooking-tips
```

#### 5. Get Ingredient Suggestions
```http
GET /ingredient-suggestions/{food_category}
```

#### 6. Get Analytics
```http
GET /analytics
```

### Example Usage

Run the example script to test all endpoints:

```bash
python example_usage.py
```

## Testing

Run the test suite:

```bash
# Install pytest if not already installed
pip install pytest

# Run tests
python -m pytest test_api.py -v
```

## Snowflake Setup Requirements

### 1. Account Setup
- Ensure Snowflake Cortex AI is enabled in your region
- Have appropriate compute warehouse running
- Verify user has necessary permissions

### 2. Required Permissions
```sql
-- Grant necessary permissions to your user
GRANT CREATE DATABASE ON ACCOUNT TO ROLE your_role;
GRANT USAGE ON WAREHOUSE your_warehouse TO ROLE your_role;
GRANT USAGE ON DATABASE WASTE2TASTE_DB TO ROLE your_role;
GRANT ALL ON SCHEMA WASTE2TASTE_DB.PUBLIC TO ROLE your_role;
```

### 3. Cortex AI Functions
The API uses Snowflake's `SNOWFLAKE.CORTEX.COMPLETE()` function. Ensure this is available in your account.

## Project Structure

```
api/
├── app.py                 # Main Flask application
├── config.py             # Configuration management
├── snowflake_client.py   # Snowflake connection and AI integration
├── food_analyzer.py      # Data processing and ranking logic
├── recipe_recommender.py # AI-powered recipe recommendations
├── test_api.py          # Test suite
├── example_usage.py     # Usage examples
├── requirements.txt     # Python dependencies
├── .env.example        # Environment variables template
└── README.md           # This documentation
```

## Data Flow

1. **Input**: Your teammate sends food disposal data via POST request
2. **Processing**: 
   - Data validation and cleaning
   - Ranking by disposal mass (least mass = most disliked)
   - Storage in Snowflake database
3. **AI Analysis**: 
   - Snowflake Cortex AI generates recipe alternatives
   - Focuses on similar ingredients and student preferences
4. **Output**: JSON response with ranked foods and recipe recommendations

## Error Handling

The API includes comprehensive error handling:

- **400 Bad Request**: Invalid input data, missing fields
- **404 Not Found**: Endpoint doesn't exist
- **405 Method Not Allowed**: Wrong HTTP method
- **500 Internal Server Error**: Database or AI service issues

All errors return JSON with timestamp and descriptive messages.

## Production Deployment

For production deployment:

1. **Use Gunicorn:**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Environment Variables:**
   - Set `FLASK_ENV=production`
   - Use strong database credentials
   - Consider using Snowflake key-pair authentication

3. **Security:**
   - Add API authentication if needed
   - Use HTTPS in production
   - Implement rate limiting

## Troubleshooting

### Common Issues

1. **Snowflake Connection Error:**
   - Verify account identifier format
   - Check network connectivity
   - Ensure warehouse is running

2. **AI Recommendations Failing:**
   - Verify Cortex AI is enabled
   - Check account permissions
   - Falls back to rule-based recommendations

3. **Import Errors:**
   - Ensure all dependencies are installed
   - Check Python version compatibility

### Logging

The API logs important events and errors. Check console output for debugging information.

## Contributing

To extend the API:

1. **Add new food categories**: Update `ingredient_mappings` in `recipe_recommender.py`
2. **Improve AI prompts**: Modify `generate_ai_recommendations()` in `snowflake_client.py`
3. **Add endpoints**: Create new routes in `app.py`
4. **Enhance analytics**: Extend `food_analyzer.py` with new metrics

## License

This project is provided as-is for educational and internal use purposes.

## 📁 Repository Structure

```
waste2taste-api/
├── README.md                    # You are here
├── QUICK_START.md              # Fast setup guide for teammates  
├── CONTRIBUTING.md             # Contribution guidelines
├── DEPLOYMENT.md               # Production deployment guide
├── LICENSE                     # MIT license
├── .gitignore                  # Git ignore file
├── .env.example               # Environment template
├── requirements.txt           # Python dependencies
├── app.py                     # Main Flask application
├── config.py                  # Configuration management
├── snowflake_client.py        # Snowflake & AI integration
├── food_analyzer.py           # Data processing logic
├── recipe_recommender.py      # Recipe recommendation engine
└── food_recommendation_ui.html # Web interface for testing
```

## 🚀 For Teammates: Getting Started

**Super quick setup?** → See [QUICK_START.md](QUICK_START.md)

**Want to contribute?** → See [CONTRIBUTING.md](CONTRIBUTING.md)

**Deploying to production?** → See [DEPLOYMENT.md](DEPLOYMENT.md)

## 🤝 Team Collaboration

### Setting Up GitHub Repository

1. **Create new repository** on GitHub
2. **Push this code:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Waste2Taste API with Snowflake AI"
   git branch -M main
   git remote add origin https://github.com/your-username/waste2taste-api.git
   git push -u origin main
   ```

### For Teammates to Clone & Use

```bash
git clone https://github.com/your-username/waste2taste-api.git
cd waste2taste-api
pip install -r requirements.txt
cp .env.example .env
# Edit .env with Snowflake credentials
python app.py
```

### Making the API Accessible to Everyone

**Option 1: Local Network Access**
- Change `app.run(host='0.0.0.0', port=5001)` in `app.py`
- Teammates access via `http://YOUR_IP:5001`

**Option 2: Cloud Deployment**
- Deploy to Heroku, Railway, or AWS (see [DEPLOYMENT.md](DEPLOYMENT.md))
- Everyone uses the same cloud URL

**Option 3: Ngrok for Development**
```bash
# Install ngrok, then:
ngrok http 5001
# Share the generated URL with teammates
```

## 🆘 Support & Resources

**For setup issues:**
- Check [QUICK_START.md](QUICK_START.md) troubleshooting section
- Open an issue on GitHub

**For technical details:**
- [Snowflake Python Connector Documentation](https://docs.snowflake.com/en/user-guide/python-connector)
- [Snowflake Cortex AI Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/llm-functions)
- [Flask Documentation](https://flask.palletsprojects.com/)

**For contributions:**
- See [CONTRIBUTING.md](CONTRIBUTING.md)
- Open pull requests for improvements

---

**Made with ❤️ by the Waste2Taste team - transforming food waste into better taste! 🍽️**