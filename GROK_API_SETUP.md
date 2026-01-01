# Grok API Setup Guide

## 🆓 Free Grok API Access

Grok API from xAI offers **$25 free credits per month** during the public beta period!

## Step-by-Step Setup

### Step 1: Create xAI Account

1. Visit the **xAI Console**: https://console.x.ai/
2. Sign up using one of these methods:
   - X (Twitter) account
   - Email address
   - Google account
   - Apple ID
3. Accept the terms, privacy policy, and confirm you're over 18

### Step 2: Generate API Key

1. After logging in, navigate to the **"API Keys"** section in the dashboard
2. Click **"Create API Key"**
3. Give it a descriptive name (e.g., "Rock Restoration AI")
4. **IMPORTANT**: Copy the API key immediately - it's only shown once!
5. Save it securely

### Step 3: Verify Free Credits

- xAI automatically provides **$25 free credits per month** during beta
- Check your dashboard to see available credits
- Credits are renewed monthly

### Step 4: Set Up in Your Project

```bash
# Activate virtual environment
source venv/bin/activate

# Install openai package (Grok uses OpenAI-compatible API)
pip install openai

# Set the API key as environment variable
export GROK_API_KEY="your-grok-api-key-here"

# Or add to your shell profile (~/.zshrc or ~/.bashrc) for persistence:
echo 'export GROK_API_KEY="your-grok-api-key-here"' >> ~/.zshrc
source ~/.zshrc
```

### Step 5: Test It

```bash
python analyze_rock.py data/images/image.png "query" --rock-type sandstone
```

The system will automatically detect and use Grok API if `GROK_API_KEY` is set!

## Usage

The system automatically uses Grok API when:
- `GROK_API_KEY` environment variable is set
- No other API keys are set (or Grok is specified as provider)

### Priority Order:
1. **Grok API** (if `GROK_API_KEY` is set) - **FREE option**
2. OpenAI API (if `OPENAI_API_KEY` is set)
3. Anthropic API (if `ANTHROPIC_API_KEY` is set)

## What You Get with Grok

- **Free $25/month credits** during beta
- Comprehensive chemicals list generation
- Enhanced restoration recommendations
- Detailed procedures and safety notes
- All AI features at no cost!

## Troubleshooting

### API Key Not Working
- Make sure you copied the full key (it's long)
- Check that credits are available in your dashboard
- Verify the key is set: `echo $GROK_API_KEY`

### "Model not found" Error
- Grok uses model name: `grok-beta`
- If that doesn't work, try: `grok-2` or check xAI docs for latest model names

### Rate Limits
- Free tier has rate limits
- Check your dashboard for usage and limits
- Upgrade if you need more capacity

## Resources

- **xAI Console**: https://console.x.ai/
- **API Documentation**: https://docs.x.ai/
- **Support**: Check xAI documentation for help

## Benefits of Using Grok

✅ **Free** - $25/month free credits  
✅ **Fast** - Quick response times  
✅ **Comprehensive** - Detailed AI-generated recommendations  
✅ **Easy Setup** - OpenAI-compatible API  
✅ **No Credit Card Required** - For free tier

Enjoy your free AI-powered rock restoration analysis! 🚀

