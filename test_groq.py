
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("GROQ_API_KEY not found in .env")
else:
    try:
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": "Reply with: Groq connection successful"
                }
            ],
            max_tokens=50
        )

        print(response.choices[0].message.content)

    except Exception as error:
        print("Groq request failed.")
        print("Error type:", type(error).__name__)
        print("Check your key, model access, and usage limits.")