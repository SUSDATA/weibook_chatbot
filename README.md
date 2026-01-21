# WeiBook Senior Backend Engineer Test Solution

## Setup
1. `pip install -r requirements.txt`
2. Set `OPENAI_API_KEY` environment variable
3. Run: `python main.py`

## Key Implementation Notes
- **Context Management**: Implemented a sliding window (removes oldest user/assistant pairs).
- **Error Handling**: Basic retry logic for rate limits, validation for image URLs.
- **Model**: Uses `gpt-4o-mini` for both chat and vision tasks.