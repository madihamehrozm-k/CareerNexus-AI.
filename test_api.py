
import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API KEY NOT FOUND")
    raise SystemExit

client = genai.Client(api_key=api_key)

for attempt in range(3):
    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents="Say Hello CareerNova AI!"
        )

        print("API KEY WORKING!")
        print(response.text)
        break

    except Exception as error:
        print(f"Attempt {attempt + 1} failed: {error}")

        if attempt < 2:
            print("Retrying in 10 seconds...")
            time.sleep(10)
        else:
            print("Please try again later.")
