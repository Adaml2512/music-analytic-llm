# AI Explanation Setup Guide

This guide explains how to set up AI-generated explanations for similarity results.

## Overview

The system uses OpenAI's API (specifically `gpt-3.5-turbo` by default) to generate user-friendly explanations of why the top similar piece was selected and what each similarity score means.

## Prerequisites

1. **OpenAI API Key**: You need an OpenAI account and API key
   - Sign up at: https://platform.openai.com/
   - Get your API key from: https://platform.openai.com/api-keys
   - The API key should start with `sk-`

2. **Python Package**: Install the OpenAI package
   ```bash
   pip install "openai>=1.0.0"
   ```
   Or if using the requirements file:
   ```bash
   pip install -r requirements.txt
   ```

## Setup Steps

### 1. Set Environment Variable

You need to set the `OPENAI_API_KEY` environment variable before running the web interface.

#### Option A: Export in Terminal (Temporary)
```bash
export OPENAI_API_KEY="sk-your-api-key-here"
python web_interface.py
```

#### Option B: Create `.env` File (Recommended)
Create a `.env` file in the project root:
```bash
OPENAI_API_KEY=sk-your-api-key-here
```

Then load it before running:
```bash
source .env  # or use python-dotenv package
python web_interface.py
```

#### Option C: Set in Shell Profile (Permanent)
Add to your `~/.zshrc` or `~/.bashrc`:
```bash
export OPENAI_API_KEY="sk-your-api-key-here"
```

Then reload:
```bash
source ~/.zshrc  # or source ~/.bashrc
```

### 2. Verify Setup

When you run the web interface, you should see:
```
✅ Analyzer loaded successfully
```

If the API key is missing, the explanation will show an error message instead of failing the entire request.

## Configuration

### Model Selection

By default, the system uses `gpt-3.5-turbo` for cost efficiency. You can change this in `src/core/ai_explanation.py`:

```python
explanation = generate_explanation_safe(
    uploaded_file=uploaded_info,
    top_result=top_result,
    metric_weights=weights,
    model="gpt-4",  # Use GPT-4 for better quality (more expensive)
    temperature=0.7,  # Adjust creativity (0.0-2.0)
    max_tokens=500  # Adjust length
)
```

### Cost Considerations

- **gpt-3.5-turbo**: ~$0.001-0.002 per explanation (recommended)
- **gpt-4**: ~$0.01-0.03 per explanation (higher quality, more expensive)

Each "Find Similar Pieces" click generates **one explanation** for the top result.

## How It Works

1. **User uploads file** and clicks "Find Similar Pieces"
2. **System calculates similarity** using music21 metrics
3. **AI explanation is generated** for the top result only
4. **Explanation appears** in a highlighted section above the results

The explanation includes:
- Why the top piece is most similar
- What each similarity percentage means
- How metric priorities affected the result
- Reference to the best-matching segment

## Troubleshooting

### "Error: OPENAI_API_KEY environment variable not set"
- Make sure you've set the environment variable (see Setup Steps above)
- Verify it's set: `echo $OPENAI_API_KEY`
- Restart your terminal/server after setting it

### "Error: OpenAI package not installed"
- Run: `pip install openai>=1.0.0`

### "Error generating explanation: ..."
- Check your API key is valid
- Verify you have credits in your OpenAI account
- Check your internet connection
- Review the error message for specific issues

### Explanation Not Appearing
- Check browser console for JavaScript errors
- Verify the API call succeeded (check server logs)
- The explanation only appears if there are similar pieces found

## Customization

### Modify the System Prompt

Edit `src/core/ai_explanation.py` to change how the AI explains results:

```python
SYSTEM_PROMPT = """Your custom instructions here..."""
```

### Adjust Explanation Length

Change `max_tokens` parameter:
- 300 = shorter explanations
- 500 = default (2-3 paragraphs)
- 800 = longer, more detailed explanations

### Change Model Parameters

Modify the `generate_explanation_safe` call in `web_interface.py`:

```python
explanation = generate_explanation_safe(
    uploaded_file=uploaded_info,
    top_result=top_result,
    metric_weights=weights,
    model="gpt-3.5-turbo",
    temperature=0.5,  # Lower = more focused, Higher = more creative
    max_tokens=600
)
```

## Security Notes

- **Never commit your API key** to version control
- Add `.env` to `.gitignore` if using that method
- Use environment variables, not hardcoded keys
- Rotate your API key if it's accidentally exposed

## Testing

To test without making API calls, you can temporarily modify `generate_explanation_safe` to return a test message:

```python
def generate_explanation_safe(...):
    return "Test explanation: This is a placeholder explanation for testing purposes."
```

## Support

If you encounter issues:
1. Check server logs for detailed error messages
2. Verify API key is set correctly
3. Test API key directly: `curl https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY"`
4. Check OpenAI dashboard for usage/quota issues

