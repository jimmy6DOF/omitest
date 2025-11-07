import argparse
import os
import time
import json
from datetime import datetime
import subprocess
from google import genai
from google.genai import types
from json_processors import (
    process_channel_json,
    process_seavoice_json,
    process_github_json,
    process_joined_text
)

# Initialize Gemini client with API key from environment
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Load prompts from prompts.json
with open('prompts.json', 'r') as f:
    PROMPTS = json.load(f)


def parse_args():
    """Parses command-line arguments."""
    parser = argparse.ArgumentParser(description="Discord Summary Tool")
    parser.add_argument("-k", "--key", required=True, help="Discord user key")
    parser.add_argument("-a", "--after", required=True, help="Start date (YYYMMDD)")
    parser.add_argument("-b", "--before", required=True, help="End date (YYYMMDD)")
    return parser.parse_args()


def format_date(date_str, end_of_day=False):
    """Converts YYYMMDD to 'YYYY-MM-DD HH:MM' format."""
    if len(date_str) != 7:
        raise ValueError("Date format must be YYYMMDD")
    
    year = "2" + date_str[0:3]
    month = date_str[3:5]
    day = date_str[5:7]
    
    time_str = "23:59" if end_of_day else "00:01"
    
    return f"{year}-{month}-{day} {time_str}"


def run_json_puller(key, after_date, before_date):
    """Pulls Discord JSON files using DiscordChatExporter."""
    print("--- Running JSON Puller ---")
    pull_dir = "001-pulled"
    clean_dir = "002-cleaned"
    os.makedirs(pull_dir, exist_ok=True)
    os.makedirs(clean_dir, exist_ok=True)

    command = [
        "./runner/DiscordChatExporter.Cli", "exportguild",
        "-t", key,
        "-g", "887789163045335081",
        "--after", after_date,
        "--before", before_date,
        "--include-vc", "true",
        "--include-threads", "all",
        "-f", "Json",
        "-o", "./001-pulled/"
    ]
    
    print("The following command will be executed to download Discord logs:")
    print(f"--> {' '.join(command)}")
    
    try:
         subprocess.run(command, check=True)
         print("JSON Puller finished successfully.")
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
         print(f"Error running DiscordChatExporter: {e}")
         print("Please ensure DiscordChatExporter.Cli is executable and in the 'runner' directory.")
         return False
    
    print("JSON Puller finished.")
    return True


def get_user_input_for_files():
    """Gets user input for categorizing files."""
    print("\n--- Categorize Files ---")
    pull_dir = "001-pulled"
    try:
        files = [f for f in os.listdir(pull_dir) if f.endswith('.json')]
    except FileNotFoundError:
        print(f"Error: Directory '{pull_dir}' not found. Did the JSON puller fail?")
        return []

    if not files:
        print(f"No JSON files found in '{pull_dir}'.")
        return []

    categorized_files = []
    for filename in files:
        while True:
            print(f"\nFile: {filename}")
            print("Categories: [A] Channel, [B] Seavoice, [C] GitHub, [D] Joined, [E] Skip")
            choice = input("Enter category (A/B/C/D/E): ").upper()

            if choice in ['A', 'B', 'C', 'D', 'E']:
                categorized_files.append({'filename': filename, 'type': choice})
                break
            else:
                print("Invalid choice. Please enter A, B, C, D, or E.")

    return categorized_files


def process_files(file_categorization):
    """Processes files based on user categorization using native Python functions."""
    print("\n--- Processing Files with Native Python ---")
    pull_dir = "001-pulled"
    clean_dir = "002-cleaned"

    if not file_categorization:
        print("No files to process.")
        return

    for file_info in file_categorization:
        input_path = os.path.join(pull_dir, file_info['filename'])
        output_filename = os.path.splitext(file_info['filename'])[0]

        print(f"\nProcessing {file_info['filename']} as Type {file_info['type']}")

        try:
            # Load the input JSON
            with open(input_path, 'r') as f_in:
                data = json.load(f_in)

            if file_info['type'] == 'A':  # Channels
                output_path = os.path.join(clean_dir, f"{output_filename}.json")
                processed_data = process_channel_json(data)
                with open(output_path, 'w') as f_out:
                    json.dump(processed_data, f_out, indent=2)
                print(f"Successfully processed channel JSON with Python")

            elif file_info['type'] == 'B':  # Seavoice
                output_path = os.path.join(clean_dir, f"{output_filename}.json")
                processed_data = process_seavoice_json(data)
                with open(output_path, 'w') as f_out:
                    json.dump(processed_data, f_out, indent=2)
                print(f"Successfully processed seavoice JSON with Python")

            elif file_info['type'] == 'C':  # GitHub
                output_path = os.path.join(clean_dir, f"{output_filename}_github.json")
                processed_data = process_github_json(data)
                with open(output_path, 'w') as f_out:
                    json.dump(processed_data, f_out, indent=2)
                print(f"Successfully processed GitHub JSON with Python")

            elif file_info['type'] == 'D':  # Joined
                output_path = os.path.join(clean_dir, f"{output_filename}_joined.txt")
                user_list = process_joined_text(data)
                with open(output_path, 'w') as f_out:
                    for user in user_list:
                        f_out.write(user + '\n')
                print(f"Successfully processed joined users with Python")

            elif file_info['type'] == 'E':  # Skip
                print(f"Skipping {file_info['filename']}.")

        except (IOError, json.JSONDecodeError) as e:
            print(f"An error occurred while processing {file_info['filename']}:")
            print(e)

    print("\nFile processing complete.")
    print(f"Cleaned files are in '{clean_dir}'.")


def call_gemini(prompt, context_data=None, system_instruction=None):
    """
    Helper function to call Gemini API.
    
    Args:
        prompt: The main prompt text
        context_data: Optional string data to include as context
        system_instruction: Optional system instruction
    
    Returns:
        Response text from Gemini
    """
    try:
        contents = []
        
        if context_data:
            contents.append(types.Part(text=context_data))
        
        contents.append(types.Part(text=prompt))
        
        config = types.GenerateContentConfig(
            temperature=0.7,
        )
        
        if system_instruction:
            config.system_instruction = system_instruction
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=config
        )
        
        return response.text if response.text else ""
    
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        raise


def summarize_type_a_files(file_categorization):
    """Finds Type-A files from the '002-cleaned' dir and generates summaries using Gemini."""
    print("\n--- Summarizing Type-A Files with Gemini ---")
    clean_dir = "002-cleaned"
    summed_dir = "003-summed"
    os.makedirs(summed_dir, exist_ok=True)

    type_a_files_info = [f for f in file_categorization if f['type'] == 'A']

    if not type_a_files_info:
        print("No Type-A files to summarize.")
        return

    print(f"Found {len(type_a_files_info)} Type-A files to summarize.")

    for i, file_info in enumerate(type_a_files_info):
        cleaned_filename = file_info['filename']
        input_path = os.path.join(clean_dir, cleaned_filename)
        
        output_md_filename = os.path.splitext(cleaned_filename)[0] + ".md"
        output_path = os.path.join(summed_dir, output_md_filename)

        if not os.path.exists(input_path):
            print(f"\n--- ERROR: Input file for summarizer not found! ---")
            print(f"File: {input_path}")
            continue

        print(f"\n--- Summarizing file {i + 1}/{len(type_a_files_info)} ---") 
        print(f"Input:  {input_path}")
        print(f"Output: {output_path}")

        try:
            # Read the JSON file
            with open(input_path, 'r') as f:
                json_content = f.read()
            
            # Call Gemini with the channel summary prompt
            summary = call_gemini(
                prompt=PROMPTS['channel_summary']['prompt'],
                context_data=json_content,
                system_instruction=PROMPTS['channel_summary']['system']
            )
            
            # Write the markdown summary
            with open(output_path, 'w') as f:
                f.write(summary)
            
            print(f"Success! Markdown summary created.")
        
        except Exception as e:
            print(f"--- ERROR during summarization ---") 
            print(f"Error: {e}")
        
        if i < len(type_a_files_info) - 1:
            print("Waiting 20 seconds before next summary call...")
            time.sleep(20)

    print("\n--- Summarization complete ---")


def create_final_summary():
    """Concatenates all individual summaries and generates a final master summary using Gemini."""
    print("\n--- Creating Final Summary with Gemini ---")
    summed_dir = "003-summed"
    concat_input_filename = "OMI_discordsums_in.md"
    final_output_filename = "OMI_discordsums_out.md"
    
    concat_input_path = os.path.join(summed_dir, concat_input_filename)
    final_output_path = os.path.join(summed_dir, final_output_filename)

    try:
        print(f"Concatenating summaries into {concat_input_path}...")
        md_files = [f for f in os.listdir(summed_dir) if f.endswith('.md') and f not in [concat_input_filename, final_output_filename]]
        
        if not md_files:
            print("No markdown summaries found to concatenate.")
            return

        with open(concat_input_path, 'w') as outfile:
            for i, fname in enumerate(md_files):
                with open(os.path.join(summed_dir, fname), 'r') as infile:
                    outfile.write(infile.read())
                
                if i < len(md_files) - 1:
                    outfile.write("\n\n---\n\n")
        
        print(f"Successfully concatenated {len(md_files)} files.")

    except IOError as e:
        print(f"--- ERROR during concatenation: {e} ---")
        return

    print("\nGenerating the final master summary with Gemini...")
    
    try:
        # Read the concatenated summaries
        with open(concat_input_path, 'r') as f:
            concat_content = f.read()
        
        # Call Gemini with the master summary prompt
        master_summary = call_gemini(
            prompt=PROMPTS['master_summary']['prompt'],
            context_data=concat_content
        )
        
        # Write the final summary
        with open(final_output_path, 'w') as f:
            f.write(master_summary)
        
        print(f"Success! Final summary created at {final_output_path}")
    
    except Exception as e:
        print(f"--- ERROR during final summarization ---") 
        print(f"Error: {e}")


def generate_augmented_json(original_json, args):
    """
    Takes the original JSON output and generates additional content via Gemini.
    The Gemini response is parsed and merged with the original JSON.
    """
    print("\n--- Generating JSON Augmentation with Gemini ---")
    
    try:
        # Convert JSON to string for Gemini context
        json_str = json.dumps(original_json, indent=2)
        
        print("Sending JSON to Gemini for augmentation...")
        print(f"Using model: gemini-2.5-flash")
        
        # Call Gemini with JSON augmentation prompt
        llm_output = call_gemini(
            prompt=PROMPTS['json_augmentation']['prompt'],
            context_data=json_str
        )
        
        print("Gemini response received. Parsing...")
        
        # Try to parse the LLM output as JSON
        try:
            # Clean up the output in case it has markdown formatting
            cleaned_output = llm_output.strip()
            if cleaned_output.startswith('```json'):
                cleaned_output = cleaned_output[7:]
            if cleaned_output.startswith('```'):
                cleaned_output = cleaned_output[3:]
            if cleaned_output.endswith('```'):
                cleaned_output = cleaned_output[:-3]
            cleaned_output = cleaned_output.strip()
            
            additional_content = json.loads(cleaned_output)
            print("Successfully parsed Gemini response as JSON")
            
            # Merge the additional content with the original JSON
            augmented_json = original_json.copy()
            augmented_json['llmAugmentation'] = additional_content
            
            print("Successfully merged Gemini content with original JSON")
            return augmented_json
            
        except json.JSONDecodeError as e:
            print(f"Warning: Could not parse Gemini output as JSON. Error: {e}")
            print(f"Gemini raw output: {llm_output[:500]}...")
            print("Proceeding with original JSON only.")
            return original_json
        
    except Exception as e:
        print(f"--- ERROR during JSON augmentation: {e} ---")
        print("Proceeding with original JSON only.")
        return original_json


def create_output_json(file_categorization, args):
    """Creates the final JSON output file."""
    print("\n--- Creating Final JSON Output ---")
    clean_dir = "002-cleaned"
    summed_dir = "003-summed"
    output_dir = "004-output"
    os.makedirs(output_dir, exist_ok=True)
    
    type_a_files = []
    type_c_file = None
    type_d_file = None

    # 1. Get categorized file paths
    for file_info in file_categorization:
        filename = file_info['filename']
        if file_info['type'] == 'A':
            json_path = os.path.join(clean_dir, filename)
            md_path = os.path.join(summed_dir, os.path.splitext(filename)[0] + ".md")
            type_a_files.append({'json_path': json_path, 'md_path': md_path})
        elif file_info['type'] == 'C':
            type_c_file = os.path.join(clean_dir, os.path.splitext(filename)[0] + "_github.json")
        elif file_info['type'] == 'D':
            type_d_file = os.path.join(clean_dir, os.path.splitext(filename)[0] + "_joined.txt")

    # 2. Read and sort Type A files by messageCount
    channel_data = []
    for file_paths in type_a_files:
        try:
            with open(file_paths['json_path'], 'r') as f:
                data = json.load(f)
                if data.get('messageCount', 0) > 0:
                    channel_data.append({
                        'messageCount': data['messageCount'],
                        'channelName': data['channel']['name'],
                        'channelCategory': data['channel']['category'],
                        'md_path': file_paths['md_path'],
                        'json_path': file_paths['json_path']
                    })
        except (IOError, json.JSONDecodeError) as e:
            print(f"Warning: Could not read or parse {file_paths['json_path']}. Skipping. Error: {e}")

    # Sort by messageCount descending
    channel_data.sort(key=lambda x: x['messageCount'], reverse=True)

    # 3. Build the final JSON structure
    output_data = {}
    
    # Get guild name from the first valid Type A file
    if channel_data:
        try:
            with open(channel_data[0]['json_path'], 'r') as f:
                first_a_data = json.load(f)
                output_data['guildName'] = first_a_data['guild']['name']
        except (IOError, json.JSONDecodeError) as e:
            print(f"Warning: Could not read guild name. Error: {e}")
            output_data['guildName'] = "Unknown"
    else:
        output_data['guildName'] = "Unknown"

    output_data['dateRange'] = {
        'after': args.after,
        'before': args.before
    }

    # Get Joins
    if type_d_file and os.path.exists(type_d_file):
        try:
            with open(type_d_file, 'r') as f:
                output_data['joins'] = [line.strip() for line in f.readlines()]
        except IOError as e:
            print(f"Warning: Could not read joins file {type_d_file}. Error: {e}")
            output_data['joins'] = []
    else:
        output_data['joins'] = []

    # Get GitHub data
    if type_c_file and os.path.exists(type_c_file):
        try:
            with open(type_c_file, 'r') as f:
                output_data['github'] = json.load(f)
        except (IOError, json.JSONDecodeError) as e:
            print(f"Warning: Could not read github file {type_c_file}. Error: {e}")
            output_data['github'] = {}
    else:
        output_data['github'] = {}

    # Get Master Summary
    summary_path = os.path.join(summed_dir, "OMI_discordsums_out.md")
    if os.path.exists(summary_path):
        try:
            with open(summary_path, 'r') as f:
                output_data['summary'] = f.read()
        except IOError as e:
            print(f"Warning: Could not read summary file {summary_path}. Error: {e}")
            output_data['summary'] = ""
    else:
        output_data['summary'] = ""

    # Get Channels
    output_data['channels'] = []
    for i, chan in enumerate(channel_data):
        content = ""
        try:
            with open(chan['md_path'], 'r') as f:
                content = f.read()
        except IOError as e:
            print(f"Warning: Could not read content for {chan['channelName']}. Error: {e}")
        
        output_data['channels'].append({
            'messageCount': chan['messageCount'],
            'order': i + 1,
            'channelName': chan['channelName'],
            'channelCategory': chan['channelCategory'],
            'content': content
        })

    # 4. Generate additional JSON content via Gemini before writing
    augmented_data = generate_augmented_json(output_data, args)
    
    # 5. Write the augmented output file
    output_filename = f"OMI-discosum-{args.before}.json"
    output_path = os.path.join(output_dir, output_filename)
    
    try:
        with open(output_path, 'w') as f:
            json.dump(augmented_data, f, indent=4)
        print(f"\nSuccessfully created final JSON file: {output_path}")
    except IOError as e:
        print(f"--- ERROR: Could not write final JSON file. Error: {e} ---")


def main():
    """Main function.""" 
    args = parse_args()
    
    try:
        after_date = format_date(args.after)
        before_date = format_date(args.before, end_of_day=True)
    except ValueError as e:
        print(f"Error: {e}")
        return
        
    print(f"Starting process for key: ***{args.key[-4:]}")
    print(f"Date range: {after_date} to {before_date}")

    if run_json_puller(args.key, after_date, before_date):
        file_categorization = get_user_input_for_files()
        process_files(file_categorization)
        summarize_type_a_files(file_categorization)
        create_final_summary()
        create_output_json(file_categorization, args)
    
    print("\nProcess complete.")


if __name__ == "__main__":
    main()
