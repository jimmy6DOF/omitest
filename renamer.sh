#!/bin/bash
#
# Run the jq :  find . -name "*.json" -type f -not -name "*seavoice*.json" -not -name "weekly.json" -not -name "keeperz.json" -exec sh -c 'jq -f ../stripper.jq "$1" > "${1%.*}_ifc.json"' _ {} \;

# Loop through all files in the current directory
for file in *; do
    # Skip if no files match or if it's a directory
    [ -e "$file" ] && [ -f "$file" ] || continue
    
    # Check if the file starts with our specific prefix
    if [[ "$file" == "OMI: Open Metaverse Interoperability Group - "* ]]; then
        # Get the file extension
        extension="${file##*.}"
        
        # 1. Remove the prefix "OMI: Open Metaverse Interoperability Group - "
        content="${file#OMI: Open Metaverse Interoperability Group - }"
        
        # 2. Remove the ID and date range pattern at the end but keep the original extension
        base_content="${content%% \[*\] (*.*}"
        
        # Create the new filename with the original extension
        new_name="${base_content}.${extension}"
        
        # Rename the file
        echo "Renaming: '$file' -> '$new_name'"
        mv "$file" "$new_name"
    else
        echo "Skipping file (doesn't match prefix): $file"
    fi
done