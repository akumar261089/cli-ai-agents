# Create requirements.txt and configuration files
requirements_content = '''# Core dependencies for AI CLI Agent
google-generativeai>=0.3.0
openai>=1.0.0
anthropic>=0.18.0

# Utility libraries
pathlib
typing-extensions>=4.0.0
pydantic>=2.0.0

# Optional dependencies for extended functionality
# Uncomment as needed:

# Web scraping (for web search tools)
# requests>=2.28.0
# beautifulsoup4>=4.11.0
# lxml>=4.9.0

# Advanced text processing
# nltk>=3.8.0
# spacy>=3.5.0

# Database connectivity
# sqlite3  # Built into Python
# psycopg2-binary>=2.9.0  # PostgreSQL
# pymongo>=4.3.0  # MongoDB

# Code formatting and linting
# black>=23.0.0
# flake8>=6.0.0
# mypy>=1.0.0

# Version control
# GitPython>=3.1.0

# Development and testing
# pytest>=7.0.0
# pytest-cov>=4.0.0
# pre-commit>=3.0.0
'''

with open("requirements.txt", "w") as f:
    f.write(requirements_content)

# Create .env template
env_template = '''# AI CLI Agent Environment Configuration
# Copy this file to .env and fill in your API keys

# LLM Provider API Keys (uncomment and set the ones you want to use)

# Google Gemini API
# GEMINI_API_KEY=your-gemini-api-key-here

# OpenAI API  
# OPENAI_API_KEY=your-openai-api-key-here

# Anthropic Claude API
# ANTHROPIC_API_KEY=your-anthropic-api-key-here

# Web Search APIs (optional)
# GOOGLE_SEARCH_API_KEY=your-google-search-api-key
# GOOGLE_SEARCH_ENGINE_ID=your-custom-search-engine-id
# BING_SEARCH_API_KEY=your-bing-search-api-key

# Database URLs (optional)
# DATABASE_URL=sqlite:///agent.db
# POSTGRES_URL=postgresql://user:password@localhost/dbname
# MONGODB_URL=mongodb://localhost:27017/agent

# Other configuration
# LOG_LEVEL=INFO
# MAX_ITERATIONS=10
# VERIFICATION_ENABLED=true
'''

with open(".env.template", "w") as f:
    f.write(env_template)

print("Requirements.txt and .env template created successfully!")