# ⚡ Waste2Taste API - Quick Start Guide

**For teammates who just want to get the Waste2Taste API running ASAP!**

## 1. Clone & Install (2 minutes)

```bash
git clone <your-repo-url>
cd waste2taste-api
pip install -r requirements.txt
```

## 2. Set Up Snowflake (3 minutes)

1. **Copy the config template:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` with your Snowflake info:**
   ```env
   SNOWFLAKE_ACCOUNT=your_account_from_snowflake_url
   SNOWFLAKE_USER=your_username
   SNOWFLAKE_PASSWORD=your_password
   ```
   
   *Get these from your Snowflake account dashboard*

## 3. Start & Test (1 minute)

```bash
python app.py
```

Then open `food_recommendation_ui.html` in your browser and click "Analyze Food Data"!

## 4. Use the API

**Send data like this:**
```bash
curl -X POST http://localhost:5001/analyze-food-data \
  -H "Content-Type: application/json" \
  -d '{
    "food_data": [
      {"food_name": "Soggy Pizza", "disposal_mass": 25.3}
    ]
  }'
```

*Higher disposal mass = more disliked food*

**Get back AI recommendations like this:**
```json
{
  "most_disliked_foods": [
    {
      "food_name": "Soggy Pizza",
      "rank": 1,
      "alternative_recipes": [
        {
          "recipe_name": "Crispy Margherita Pizza",
          "improvements": "Use high heat, pre-bake crust, quality ingredients",
          "estimated_popularity": 9.0
        }
      ]
    }
  ]
}
```

## Troubleshooting

**API won't start?**
- Check your Snowflake credentials in `.env`
- Try `pip install flask-cors`

**No AI recommendations?**
- Make sure Cortex AI is enabled in your Snowflake account
- The API will use fallback recommendations if AI fails

**Port issues?**
- Change `port=5001` to `port=5002` in `app.py`

## Need Help?

- Check the main [README.md](README.md) for detailed setup
- Look at [CONTRIBUTING.md](CONTRIBUTING.md) for development info
- Open an issue on GitHub

**That's it! Your Waste2Taste API is ready! 🚀**