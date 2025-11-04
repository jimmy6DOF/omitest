import argparse
import subprocess
import os
import time
import json
from datetime import datetime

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
    
    time = "23:59" if end_of_day else "00:01"
    
    return f"{year}-{month}-{day} {time}"

def run_json_puller(key, after_date, before_date):
    """Pulls Discord JSON files."""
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
    """Processes files based on user categorization."""
    print("\n--- Processing Files ---")
    pull_dir = "001-pulled"
    clean_dir = "002-cleaned"

    if not file_categorization:
        print("No files to process.")
        return

    for file_info in file_categorization:
        input_path = os.path.join(pull_dir, file_info['filename'])
        output_filename = os.path.splitext(file_info['filename'])[0]
        command = None

        print(f"\nProcessing {file_info['filename']} as Type {file_info['type']}")

        try:
            if file_info['type'] == 'A': # Channels
                output_path = os.path.join(clean_dir, f"{output_filename}.json")
                command = ['jq', '-f', './stripper.jq', input_path]
                with open(output_path, 'w') as f_out:
                    subprocess.run(command, stdout=f_out, check=True, text=True)

            elif file_info['type'] == 'B': # Seavoice
                output_path = os.path.join(clean_dir, f"{output_filename}.json")
                command = ['jq', '-f', './stripper_seavoice.jq', input_path]
                with open(output_path, 'w') as f_out:
                    subprocess.run(command, stdout=f_out, check=True, text=True)

            elif file_info['type'] == 'C': # GitHub
                output_path = os.path.join(clean_dir, f"{output_filename}_github.json")
                # no good jq_filter = '[ .messages[]?.embeds[]?.title | select(type == "string") | match("\[([^\]]+)\]") | .captures[0].string? // empty | select(. != "") ] | group_by(.) | map({channel: .[0], count: length})'
                jq_filter = '[ .messages[]?.embeds[]?.title | select(type == "string") | match("\\\\[([^\\\\]]+)\\\\]") | .captures[0].string? // empty | select(. != "") ] | group_by(.) | map({channel: .[0], count: length})'
                command = ['jq', jq_filter, input_path]
                with open(output_path, 'w') as f_out:
                    subprocess.run(command, stdout=f_out, check=True, text=True)

            elif file_info['type'] == 'D': # Joined
                output_path = os.path.join(clean_dir, f"{output_filename}_joined.txt")
                jq_filter = r'.messages[] | "\(.author.nickname) (\(.author.name))"'
                command = ['jq', '-r', jq_filter, input_path]
                with open(output_path, 'w') as f_out:
                    subprocess.run(command, stdout=f_out, check=True, text=True)

            elif file_info['type'] == 'E': # Skip
                print(f"Skipping {file_info['filename']}.")

            if command:
                print(f"Successfully processed with command: {' '.join(command)}")

        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            print(f"An error occurred while processing {file_info['filename']}:")
            print(e)

    print("\nFile processing complete.")
    print(f"Cleaned files are in '{clean_dir}'.")

def summarize_type_a_files(file_categorization):
    """Finds Type-A files from the '002-cleaned' dir and generates summaries."""
    print("\n--- Summarizing Type-A Files ---")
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

        command = f"cat '{input_path}' | llm -m gemini-flash-latest -o thinking_budget 2200 -t omi_discochans > '{output_path}'"

        try:
            subprocess.run(command, shell=True, check=True, text=True, capture_output=True)
            print(f"Success! Markdown summary created.")
        except subprocess.CalledProcessError as e:
            print(f"--- ERROR during summarization ---") 
            print(f"Command failed with exit code {e.returncode}")
            print(f"Stderr: {e.stderr}")
            print(f"Stdout: {e.stdout}")
        
        if i < len(type_a_files_info) - 1:
            print("Waiting 20 seconds before next summary call...")
            time.sleep(20)

    print("\n--- Summarization complete ---")

def create_final_summary():
    """Concatenates all individual summaries and generates a final master summary."""
    print("\n--- Creating Final Summary ---")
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

    print("\nGenerating the final master summary...")
    
    prompt = 'Please summarize the activity of this discord server over the month as contained in the concatenated summarized channel details in this markdown file. Skip over any channel with zero messages. Your output will be used for the introduction to the markdown file of discord summaries SO MAKE IT AMAZING !!!'
    
    command = f"llm -m gemini-flash-latest '{prompt}' -a '{concat_input_path}' > '{final_output_path}'"

    try:
        subprocess.run(command, shell=True, check=True, text=True, capture_output=True)
        print(f"Success! Final summary created at {final_output_path}")
    except subprocess.CalledProcessError as e:
        print(f"--- ERROR during final summarization ---") 
        print(f"Command failed with exit code {e.returncode}")
        print(f"Stderr: {e.stderr}")
        print(f"Stdout: {e.stdout}")

def generate_augmented_json(original_json, args):
    """
    Takes the original JSON output and generates additional content via LLM.
    The LLM response is parsed and merged with the original JSON.
    """
    import tempfile
    
    # Create a temporary file to hold the JSON for the LLM prompt
    temp_json_path = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as temp_file:
            json.dump(original_json, temp_file, indent=4)
            temp_json_path = temp_file.name
        
        print(f"Temporary JSON created at: {temp_json_path}")
        
        # DUMMY PROMPT - Replace this with your actual prompt later
        prompt = """Please analyze the provided Discord summary JSON and generate additional insights.
        
Your task:
1. Review the channel summaries and overall server activity
2. Generate a JSON object with the following fields:
   - "highlights": array of 3-5 key highlights from the month
   - "topContributors": array of top 3-5 most active/mentioned participants
   - "themes": array of 3-5 major discussion themes
   - "recommendations": array of 2-3 recommendations for future discussions

Output ONLY valid JSON, no markdown formatting, no explanatory text.
"""
        
        print("Sending JSON to LLM for augmentation...")
        print(f"Using model: gemini-flash-latest")
        
        # Run the LLM command with the JSON as context
        command = f"llm -m gemini-flash-latest '{prompt}' -a '{temp_json_path}'"
        
        result = subprocess.run(command, shell=True, check=True, text=True, capture_output=True)
        llm_output = result.stdout.strip()
        
        print("LLM response received. Parsing...")
        
        # Try to parse the LLM output as JSON
        try:
            additional_content = json.loads(llm_output)
            print("Successfully parsed LLM response as JSON")
            
            # Merge the additional content with the original JSON
            augmented_json = original_json.copy()
            augmented_json['llmAugmentation'] = additional_content
            
            print("Successfully merged LLM content with original JSON")
            return augmented_json
            
        except json.JSONDecodeError as e:
            print(f"Warning: Could not parse LLM output as JSON. Error: {e}")
            print(f"LLM raw output: {llm_output[:500]}...")
            print("Proceeding with original JSON only.")
            return original_json
        
    except subprocess.CalledProcessError as e:
        print(f"--- ERROR during LLM augmentation ---")
        print(f"Command failed with exit code {e.returncode}")
        print(f"Stderr: {e.stderr}")
        print(f"Stdout: {e.stdout}")
        print("Proceeding with original JSON only.")
        return original_json
    
    except Exception as e:
        print(f"--- ERROR during JSON augmentation: {e} ---")
        print("Proceeding with original JSON only.")
        return original_json
    
    finally:
        # Clean up temporary file
        if temp_json_path and os.path.exists(temp_json_path):
            os.remove(temp_json_path)
            print(f"Temporary file cleaned up")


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

    # 4. Generate additional JSON content via LLM before writing
    print("\n--- Generating Additional JSON Content via LLM ---")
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