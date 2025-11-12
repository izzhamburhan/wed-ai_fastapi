# DeepSeek API Setup Guide

The Wedding Card Generator supports DeepSeek API, which is OpenAI-compatible and offers cost-effective LLM services.

## Why DeepSeek?

- **Cost-effective**: Significantly cheaper than OpenAI
- **OpenAI-compatible**: Uses the same API format
- **Good performance**: Competitive quality for most tasks
- **Easy migration**: Just change 3 environment variables

## Setup Steps

### 1. Get DeepSeek API Key

1. Go to [DeepSeek Platform](https://platform.deepseek.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the API key (starts with `sk-`)

### 2. Configure Environment Variables

Update your `.env` file with these settings:

```bash
# DeepSeek Configuration
OPENAI_API_KEY=sk-your-deepseek-api-key-here
OPENAI_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-chat
```

### 3. Available Models

DeepSeek offers several models:

- **deepseek-chat**: General purpose chat model (recommended)
- **deepseek-coder**: Optimized for code generation
- **deepseek-reasoner**: Enhanced reasoning capabilities

For wedding card generation, use `deepseek-chat`.

### 4. Verify Configuration

Start your backend server:

```bash
python start.py
```

Check the health endpoint:

```bash
curl http://localhost:8000/api/ai/health
```

You should see:
```json
{
  "status": "healthy",
  "service": "openai",
  "configured": true,
  "message": "AI service is ready"
}
```

### 5. Test the API

Try generating a wedding card:

```bash
curl -X POST http://localhost:8000/api/ai/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Create a wedding card for John and Jane on December 25, 2025 at Grand Hotel"
  }'
```

## Switching Between OpenAI and DeepSeek

### Use OpenAI

```bash
OPENAI_API_KEY=sk-your-openai-key
OPENAI_BASE_URL=
LLM_MODEL=gpt-4-turbo-preview
```

### Use DeepSeek

```bash
OPENAI_API_KEY=sk-your-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-chat
```

## Cost Comparison

| Provider | Model | Input (per 1M tokens) | Output (per 1M tokens) |
|----------|-------|----------------------|------------------------|
| OpenAI | GPT-4 Turbo | $10.00 | $30.00 |
| OpenAI | GPT-3.5 Turbo | $0.50 | $1.50 |
| DeepSeek | deepseek-chat | $0.14 | $0.28 |

*Prices as of 2024. Check official websites for current pricing.*

## Troubleshooting

### Error: "OpenAI API key not configured"

Make sure `OPENAI_API_KEY` is set in your `.env` file.

### Error: "Connection failed"

Check that `OPENAI_BASE_URL` is set to `https://api.deepseek.com` (no trailing slash).

### Error: "Model not found"

Verify you're using a valid DeepSeek model name like `deepseek-chat`.

### Poor Response Quality

Try adjusting the temperature in `llm_service.py` (currently 0.3). Lower = more consistent, Higher = more creative.

## Performance Tips

1. **Use deepseek-chat for general tasks**: It's the most balanced model
2. **Monitor token usage**: Check logs for token consumption
3. **Implement caching**: Cache common prompts to reduce API calls
4. **Set appropriate timeouts**: Current timeout is 30 seconds

## Support

- DeepSeek Documentation: https://platform.deepseek.com/docs
- DeepSeek Discord: Check their website for community links
- API Status: https://status.deepseek.com/

## Notes

- The implementation uses the OpenAI Python SDK, which is compatible with DeepSeek
- All error handling, retry logic, and logging work the same way
- You can switch between providers without code changes
