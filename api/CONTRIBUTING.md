# Contributing to Waste2Taste API

Thank you for your interest in contributing to the Waste2Taste project! 🍽️

## Quick Start for Contributors

1. **Fork the repository**
2. **Clone your fork:**
   ```bash
   git clone https://github.com/your-username/waste2taste-api.git
   cd waste2taste-api
   ```
3. **Set up development environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. **Configure Snowflake** (see main README.md)
5. **Test your setup:**
   ```bash
   python app.py
   ```

## How to Contribute

### 🐛 Bug Reports
- Use the GitHub issue tracker
- Include steps to reproduce
- Mention your Python/Snowflake versions

### 💡 Feature Requests
- Open an issue with the "enhancement" label
- Describe the problem you're solving
- Explain how it helps dining halls

### 🔧 Code Contributions
1. Create a feature branch: `git checkout -b feature-name`
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## Code Guidelines

- **Follow existing code style**
- **Add docstrings** to new functions
- **Test with real Snowflake data** when possible
- **Update README.md** if adding new features

## Testing Your Changes

1. **Test API endpoints:**
   ```bash
   curl http://localhost:5001/health
   ```

2. **Test web interface:**
   - Open `food_recommendation_ui.html`
   - Try sample data and real data

3. **Test AI recommendations:**
   - Verify Snowflake Cortex AI responses
   - Check recommendation quality

## Snowflake Setup for Contributors

You'll need access to Snowflake with Cortex AI enabled. If you don't have access:
- Use the fallback recommendation system
- Focus on data processing and API improvements
- Test with mock data

## Questions?

Open an issue or reach out to the team! We're here to help. 🚀