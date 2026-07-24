<p align="center">
  <a href="https://devpost.com/software/waste2taste-etwp34">
    <img src="./docs/assets/waste2taste-logo.png" alt="Waste2Taste" width="280" />
  </a>
</p>

<p align="center"><strong>Turning dining hall plate waste into better menu decisions.</strong></p>

<p align="center">
  <a href="https://devpost.com/software/waste2taste-etwp34">
    <img src="https://img.shields.io/badge/HackGT_12-Best_Use_of_Snowflake_API-58B82A?style=flat-square" alt="HackGT 12 Best Use of Snowflake API winner" />
  </a>
  <a href="https://www.youtube.com/watch?v=Y-lFZVAZ9Hg">
    <img src="https://img.shields.io/badge/Watch_the_demo-YouTube-FF0000?style=flat-square&logo=youtube&logoColor=white" alt="Watch the Waste2Taste demo" />
  </a>
  <img src="https://img.shields.io/badge/Flask-3.0-000000?style=flat-square&logo=flask&logoColor=white" alt="Flask 3.0" />
  <img src="https://img.shields.io/badge/Snowflake-Cortex-29B5E8?style=flat-square&logo=snowflake&logoColor=white" alt="Snowflake Cortex" />
</p>

<p align="center">
  <img src="./docs/assets/recommendations-dashboard.png" alt="Waste2Taste dashboard showing ranked dishes and recommended swaps" width="900" />
</p>

## What Waste2Taste does

Dining hall dish returns hold useful feedback that usually gets thrown away. Waste2Taste measures what students leave behind, ranks dishes by wasted mass, and gives chefs practical recipe alternatives built around similar ingredients.

Across the full project, a camera and computer-vision pipeline estimate the food left on each plate. This repository contains the API layer that validates those measurements, moves data between Supabase and Snowflake, analyzes waste patterns, and uses Snowflake Cortex to generate menu recommendations.

## How it works

1. Plate images are converted into food names and estimated leftover mass.
2. Measurements are sent to Supabase through the Flask API.
3. The API cleans and ranks the data with Pandas, then stores it in Snowflake.
4. Snowflake Cortex suggests alternative recipes for the least popular dishes.
5. The dashboard turns the results into a decision feed for dining hall staff.

## API

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Check whether the service is running |
| `POST /store-disposal-data` | Store one measurement or a batch in Supabase |
| `POST /analyze-food-data` | Analyze measurements supplied in the request |
| `POST /analyze-food-data-auto` | Fetch recent Supabase data and analyze it |
| `GET /get-recommendations` | Retrieve ranked dishes and recipe alternatives |
| `GET /analytics` | Summarize disposal patterns and statistics |
| `GET /cooking-tips` | Return general cooking improvement ideas |

## Run it locally

You will need Python 3.11 or newer, a Snowflake account, and access to Snowflake Cortex. Supabase is optional unless you want automatic data ingestion.

```bash
git clone https://github.com/NavadeepBudda/waste2taste-api.git
cd waste2taste-api/api

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Add your Snowflake credentials to .env

python app.py
```

The API starts at [http://localhost:5001](http://localhost:5001). Test it with:

```bash
curl http://localhost:5001/health
```

## Built with

Python, Flask, Pandas, Supabase, Snowflake, and Snowflake Cortex.

## Recognition

Waste2Taste won **Best Use of Snowflake API** at [HackGT 12: Midnight at the Museum](https://hackgt-12.devpost.com/).

Built by [Navadeep Budda](https://github.com/NavadeepBudda), [Albert Zheng](https://devpost.com/anpei-zheng), [Eli Campos](https://devpost.com/elicamposbusiness), and [Gabriella Conde](https://devpost.com/gab-conde).

For deeper setup and integration notes, see the [API guide](./api/README.md), [Raspberry Pi integration](./api/RASPBERRY_PI_INTEGRATION.md), and [Supabase data guide](./api/SUPABASE_DATA_GUIDE.md).

This project is available under the [MIT License](./api/LICENSE).
