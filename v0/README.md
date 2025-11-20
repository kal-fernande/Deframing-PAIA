pip install requests
export OPENAI_API_KEY="sk-...your-key..." - add to environment variables
python agent.py

Add to chrome:://extensions or reload
python -m uvicorn server:app --host 127.0.0.1 --port 8000 --reload
open and prompt. 
