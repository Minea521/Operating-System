#!/bin/bash
# Exercise 7 - File existence and permission checker

# You can either hardcode a path or take it as input
file_path="/etc/passwd"  # Example path, change as needed

echo "Checking file: $file_path"

# Check if file exists
if [ -e "$file_path" ]; then
    echo "$file_path exists."
    
    # Check if it's a regular file (optional, based on exercise)
    if [ -f "$file_path" ]; then
        echo "It's a regular file."
    fi
    
    echo "File permissions: $(ls -l "$file_path" | awk '{print $1}')"
    
    # Check write permission
    if [ -w "$file_path" ]; then
        echo "You have permissions to edit '$file_path'."
    else
        echo "You do NOT have permissions to edit '$file_path'."
    fi
else
    echo "$file_path does not exist."
fi
