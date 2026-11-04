import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env
load_dotenv()

# Read API key
api_key = os.getenv("OPENROUTER_API_KEY")

# Connect to OpenRouter
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

# Send a request to the free model
response = client.chat.completions.create(
    model="openrouter/free",
    messages=[
        {
            "role": "user",
            "content": "Explain what an AI agent is in simple words."
        }
    ]
)

# Print AI response
print(response.choices[0].message.content)