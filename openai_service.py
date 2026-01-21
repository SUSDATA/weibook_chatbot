import openai
from openai import OpenAI
import time

class OpenAIService:
    """
    Handles all interactions with the OpenAI API.
    Includes basic error handling for rate limits and network issues.
    """
    def __init__(self, api_key, model="gpt-4o-mini"):
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def chat_completion(self, messages, max_retries=3):
        """
        Sends conversation history to Chat Completions API.
        Implements basic retry logic for rate limits.
        """
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=500  # Limit response length
                )
                return response.choices[0].message.content
            
            except openai.RateLimitError:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff: 2, 4, 8 seconds
                    print(f"Rate limit hit. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    raise Exception("Rate limit error persists after retries. Please wait a moment.")
            
            except openai.APIConnectionError:
                if attempt < max_retries - 1:
                    print(f"Network error. Retry {attempt + 1}/{max_retries}...")
                    time.sleep(1)
                else:
                    raise Exception("Network error. Check your connection.")
            
            except Exception as e:
                raise Exception(f"OpenAI API error: {str(e)}")

    def analyze_image(self, image_url, prompt="What's in this image?"):
        """
        Sends an image URL to the Vision API for analysis.
        """
        try:
            response = self.client.responses.create(
                model=self.model, 
                input=[{
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": prompt},
                        {
                            "type": "input_image",
                            "image_url": image_url
                        },
                    ],
                }],
                max_output_tokens=500
            )
            return response.output_text
        except Exception as e:
            raise Exception(f"Image analysis failed: {str(e)}")