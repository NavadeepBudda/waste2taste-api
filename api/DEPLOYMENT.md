# 🚀 Waste2Taste API - Deployment Guide

## Local Development

See main [README.md](README.md) for local setup instructions.

## Production Deployment Options

### Option 1: Simple Cloud Deployment (Recommended)

**Using Heroku:**
1. Install [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli)
2. Create a new Heroku app:
   ```bash
   heroku create your-waste2taste-api
   ```
3. Set environment variables:
   ```bash
   heroku config:set SNOWFLAKE_ACCOUNT=your_account
   heroku config:set SNOWFLAKE_USER=your_user
   heroku config:set SNOWFLAKE_PASSWORD=your_password
   heroku config:set SNOWFLAKE_DATABASE=WASTE2TASTE_DB
   heroku config:set SNOWFLAKE_SCHEMA=PUBLIC
   heroku config:set SNOWFLAKE_WAREHOUSE=COMPUTE_WH
   heroku config:set SNOWFLAKE_ROLE=ACCOUNTADMIN
   ```
4. Deploy:
   ```bash
   git push heroku main
   ```

**Using Railway:**
1. Connect GitHub repo to [Railway](https://railway.app)
2. Add environment variables in Railway dashboard
3. Deploy automatically on git push

### Option 2: Docker Deployment

1. **Create Dockerfile:**
   ```dockerfile
   FROM python:3.11-slim
   
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY . .
   EXPOSE 5001
   
   CMD ["gunicorn", "--bind", "0.0.0.0:5001", "app:app"]
   ```

2. **Build and run:**
   ```bash
   docker build -t waste2taste-api .
   docker run -p 5001:5001 --env-file .env waste2taste-api
   ```

### Option 3: Traditional Server

**Using gunicorn:**
```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:5001 --workers 4 app:app
```

**Using systemd service:**
```ini
[Unit]
Description=Waste2Taste API
After=network.target

[Service]
User=your-user
WorkingDirectory=/path/to/your/api
Environment=PATH=/path/to/your/venv/bin
ExecStart=/path/to/your/venv/bin/gunicorn --bind 0.0.0.0:5001 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

## Environment Variables

Required for all deployments:

```env
SNOWFLAKE_ACCOUNT=your_account_identifier
SNOWFLAKE_USER=your_username
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_DATABASE=WASTE2TASTE_DB
SNOWFLAKE_SCHEMA=PUBLIC
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_ROLE=ACCOUNTADMIN
FLASK_ENV=production
FLASK_DEBUG=False
```

## Security Considerations

- **Never commit `.env` files** (included in `.gitignore`)
- **Use strong Snowflake passwords**
- **Restrict Snowflake role permissions** in production
- **Enable HTTPS** for production deployments
- **Consider API rate limiting** for public deployments

## Monitoring

**Health Check Endpoint:**
```bash
curl https://your-api-url.com/health
```

**Log Monitoring:**
- Check application logs for Snowflake connection issues
- Monitor API response times
- Track error rates

## Scaling

For high traffic:
- **Increase gunicorn workers**: `--workers 8`
- **Use connection pooling** for Snowflake
- **Consider caching** frequent recommendations
- **Load balance** multiple API instances

## Team Access

**For teammates to use deployed API:**
1. Share the deployed URL (e.g., `https://your-food-api.herokuapp.com`)
2. Update `food_recommendation_ui.html` API URL
3. Use the same JSON format as local development

**Example production usage:**
```bash
curl -X POST https://your-waste2taste-api.herokuapp.com/analyze-food-data \
  -H "Content-Type: application/json" \
  -d '{"food_data": [{"food_name": "Pizza", "disposal_mass": 10}]}'
```