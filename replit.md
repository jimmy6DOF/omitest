# Discord Summarization Workflow

## Overview
This is a Python CLI tool designed to automate the process of pulling, cleaning, categorizing, and summarizing Discord channel content over a specified date range. The tool uses DiscordChatExporter, jq for JSON processing, and the llm CLI tool for AI-powered summarization.

## Project Structure
- **discosum.py**: Main Python script that orchestrates the entire workflow
- **runner/**: Contains the DiscordChatExporter.Cli executable and .NET runtime dependencies
- **stripper.jq**: jq filter for cleaning standard channel JSON data
- **stripper_seavoice.jq**: jq filter for cleaning voice channel JSON data
- **omi_discochans.yaml**: Template configuration for the llm tool with custom prompts
- **001-pulled/**: Directory for raw Discord JSON exports
- **002-cleaned/**: Directory for processed/cleaned JSON files
- **003-summed/**: Directory for AI-generated markdown summaries
- **004-output/**: Directory for final consolidated JSON output

## Dependencies
- Python 3.12+
- jq (JSON processor)
- llm CLI tool (for AI summarization)
- DiscordChatExporter.Cli (.NET executable in runner/)

## Usage
The script is run from the command line:
```bash
python discosum.py -k <DISCORD_KEY> -a <START_DATE> -b <END_DATE>
```

Arguments:
- `-k`: Discord user authentication key
- `-a`: Start date in YYYMMDD format (e.g., 0250901 for Sep 1, 2025)
- `-b`: End date in YYYMMDD format

## Workflow Pipeline
1. **Data Pull**: Fetches Discord messages using DiscordChatExporter.Cli
2. **Interactive Categorization**: User categorizes each channel (Channel/Seavoice/GitHub/Joined/Skip)
3. **Cleaning**: Applies jq filters based on category
4. **Individual Summaries**: Generates AI summaries for each channel using llm tool
5. **Master Summary**: Creates a consolidated summary of all channels
6. **JSON Augmentation**: Uses LLM to generate additional insights from the compiled data
7. **Final Output**: Generates a structured JSON file with all data and LLM augmentation

## Configuration
- The llm tool uses templates stored in YAML files
- DiscordChatExporter pulls from guild ID: 887789163045335081
- Summaries use the gemini-flash-latest model with a thinking budget of 2200

## Recent Changes
- 2025-11-07: Created native Python version (discosum_v2.py) with Gemini API
  - **New Files**:
    - `discosum_v2.py`: Fully native Python implementation
    - `json_processors.py`: Python functions replacing jq filters
    - `prompts.json`: Centralized prompt configuration
  - **Changes**:
    - Removed dependencies on jq and llm CLI tools
    - Direct Google Gemini API integration via google-genai package
    - Native Python JSON processing replaces all jq filters
    - All prompts now loaded from prompts.json for easy customization
    - Uses Replit secrets for GEMINI_API_KEY management
  - **Backward Compatibility**:
    - Original `discosum.py` still available with jq/llm CLI approach
    - Both versions can coexist in the repository
- 2025-11-04: Added LLM augmentation step before final JSON output
  - New `generate_augmented_json()` function processes the compiled JSON through an LLM
  - Generates additional insights (highlights, themes, contributors, recommendations)
  - Merges LLM-generated content with original JSON under 'llmAugmentation' field
  - Uses dummy prompt that can be customized later
  - Includes error handling to fall back to original JSON if LLM call fails
- 2025-11-04: Initial Replit setup completed
  - Installed jq system dependency
  - Installed llm CLI tool via pip
  - Made DiscordChatExporter.Cli executable
  - Created project documentation

## User Preferences
None documented yet.

## Notes
- This is a CLI tool, not a web application
- Requires interactive user input during categorization step
- Uses external AI service (via llm tool) for summarization
- 20-second delay between API calls to avoid rate limits
