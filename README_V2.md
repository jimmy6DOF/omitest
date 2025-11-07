# Discord Summarization Tool v2 - Native Python Implementation

## Overview
This is a fully native Python implementation of the Discord summarization workflow. Unlike the original version that relies on external CLI tools (jq, llm), this version uses Python libraries exclusively for all processing and AI summarization.

## Key Differences from Original

### Version 1 (discosum.py)
- Uses `jq` command-line tool for JSON processing
- Uses `llm` CLI tool for AI summarization  
- Requires external tool dependencies

### Version 2 (discosum_v2.py) - **This Version**
- Pure Python JSON processing with `json_processors.py`
- Direct Google Gemini API integration via `google-genai` package
- All prompts managed in `prompts.json` for easy customization
- Uses Replit Secrets for secure API key management
- No external CLI tools required (except DiscordChatExporter)

## New Files

- **discosum_v2.py**: Main script with native Python implementation
- **json_processors.py**: Python functions that replace jq filters
- **prompts.json**: Centralized configuration for all AI prompts

## Dependencies

- Python 3.12+
- `google-genai`: Google Gemini API client
- DiscordChatExporter.Cli (.NET executable in `runner/`)
- GEMINI_API_KEY (stored in Replit Secrets)

## Usage

```bash
python discosum_v2.py -k <DISCORD_KEY> -a <START_DATE> -b <END_DATE>
```

Arguments:
- `-k`: Discord user authentication key
- `-a`: Start date in YYYMMDD format (e.g., 0250901 for Sep 1, 2025)
- `-b`: End date in YYYMMDD format

## Workflow

1. **Data Pull**: Fetches Discord messages using DiscordChatExporter.Cli (unchanged)
2. **Interactive Categorization**: User categorizes each channel (unchanged)
3. **Cleaning**: Applies Python JSON processing functions (replaces jq)
4. **Individual Summaries**: Generates AI summaries using direct Gemini API calls (replaces llm CLI)
5. **Master Summary**: Creates consolidated summary using Gemini API (replaces llm CLI)
6. **JSON Augmentation**: Uses Gemini to generate additional insights
7. **Final Output**: Generates structured JSON file with all data

## Customizing Prompts

Edit `prompts.json` to customize the AI behavior:

```json
{
  "channel_summary": {
    "system": "Your system instruction here...",
    "prompt": "Your channel summarization prompt here..."
  },
  "master_summary": {
    "prompt": "Your master summary prompt here..."
  },
  "json_augmentation": {
    "prompt": "Your JSON augmentation prompt here..."
  }
}
```

## JSON Processing Functions

The `json_processors.py` module contains:

- `process_channel_json()`: Processes standard channel JSON (replaces stripper.jq)
- `process_seavoice_json()`: Processes voice channel JSON (replaces stripper_seavoice.jq)
- `process_github_json()`: Extracts GitHub activity data (replaces inline jq filter)
- `process_joined_text()`: Extracts user join information (replaces inline jq filter)

These functions produce identical output to their jq counterparts.

## API Key Setup

The Gemini API key is managed through Replit Secrets:
1. Go to https://aistudio.google.com/apikey to get your Gemini API key
2. Add it to Replit Secrets as `GEMINI_API_KEY`
3. The script automatically reads it from environment variables

## Backward Compatibility

Both versions coexist in this repository:
- Use `discosum.py` for the original jq/llm CLI approach
- Use `discosum_v2.py` for the native Python approach

Choose the version that best fits your workflow and environment.
