# Grok API Credits Issue - How to Fix

## Problem
You're seeing this error:
```
Error code: 403 - Your newly created team doesn't have any credits or licenses yet.
```

## Solution

### Option 1: Add Credits to Your Grok Account (Recommended)

1. **Visit the xAI Console**: https://console.x.ai/
2. **Log in** with your account
3. **Navigate to Billing/Credits** section
4. **Add credits** to your account
   - During beta, you may get $25 free credits per month
   - If free credits aren't showing, you may need to:
     - Complete account verification
     - Wait for monthly credit allocation
     - Or purchase credits

5. **Verify credits** are available in your dashboard

### Option 2: Use Alternative API (OpenAI or Anthropic)

If you have access to other AI APIs, you can use them instead:

#### Using OpenAI:
```bash
export OPENAI_API_KEY="your-openai-key"
unset GROK_API_KEY  # Disable Grok
```

#### Using Anthropic:
```bash
export ANTHROPIC_API_KEY="your-anthropic-key"
unset GROK_API_KEY  # Disable Grok
```

### Option 3: Continue Without AI Enhancement

The system works perfectly fine without AI enhancement! It will:
- ✅ Use the knowledge base (markdown files)
- ✅ Provide restoration recommendations
- ✅ Generate PDF conservation plans
- ✅ Show safety warnings
- ❌ Just won't have AI-enhanced chemical lists (but will still extract from knowledge base)

## Current Status

Your system is **working correctly** even with the API error. The analysis completed successfully and generated:
- ✅ Knowledge base search results
- ✅ Restoration recommendations
- ✅ JSON output file
- ⚠️ PDF generation (now fixed with reportlab installation)

## Next Steps

1. **Check your xAI console** for credits: https://console.x.ai/
2. **Run the analysis again** - it should work even without AI
3. **Try again after adding credits** to get AI-enhanced recommendations

## Test Without AI

The system gracefully handles API errors and continues working:

```bash
python analyze_rock.py data/images/image.png "what is the problem and how to restore it?" --rock-type sandstone
```

You'll get full analysis results, just without AI enhancement.

