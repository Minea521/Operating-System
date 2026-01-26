#!/bin/bash
# Download Manager Script
# Organizes files by their extensions into separate folders

# Color codes for output (optional)
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to organize files
organize_files() {
    echo -e "${BLUE}=== Download Manager ===${NC}"
    echo "Scanning current directory: $(pwd)"
    echo ""
    
    # Counter for files processed
    files_processed=0
    folders_created=0
    
    # Loop through all files in current directory (excluding directories)
    for file in *; do
        # Skip if it's a directory
        if [ -d "$file" ]; then
            continue
        fi
        
        # Skip the script itself
        if [ "$file" = "$(basename "$0")" ]; then
            continue
        fi
        
        # Get file extension (everything after the last dot)
        # If no extension, use "no_extension" category
        if [[ "$file" == *.* ]]; then
            extension="${file##*.}"
            # Convert extension to lowercase for consistency
            extension=$(echo "$extension" | tr '[:upper:]' '[:lower:]')
        else
            extension="no_extension"
        fi
        
        # Skip files starting with dot (hidden files)
        if [[ "$file" == .* ]]; then
            echo -e "${YELLOW}Skipping hidden file: $file${NC}"
            continue
        fi
        
        # Create folder if it doesn't exist
        if [ ! -d "$extension" ]; then
            echo -e "${GREEN}Creating folder: $extension/${NC}"
            mkdir -p "$extension"
            ((folders_created++))
        fi
        
        # Move file to appropriate folder
        echo "Moving: $file -> $extension/"
        mv "$file" "$extension/"
        
        ((files_processed++))
    done
    
    # Summary
    echo ""
    echo -e "${BLUE}=== Summary ===${NC}"
    echo "Files processed: $files_processed"
    echo "Folders created: $folders_created"
    
    if [ $files_processed -eq 0 ]; then
        echo -e "${YELLOW}No files to organize.${NC}"
    else
        echo -e "${GREEN}Organization complete!${NC}"
        echo "Current directory structure:"
        ls -la
    fi
}

# Function to create test files (optional - for testing)
create_test_files() {
    echo -e "${YELLOW}Creating test files for demonstration...${NC}"
    
    # Create files with different extensions
    touch document.pdf image.jpg image.png data.txt script.sh archive.zip music.mp3 video.mp4 code.py code.js index.html style.css
    
    # Create a file without extension
    touch README
    
    # Create a hidden file
    touch .hidden_file
    
    echo "Test files created."
    ls -la
    echo ""
}

# Function to undo organization (optional - for testing)
undo_organization() {
    echo -e "${YELLOW}Undoing organization...${NC}"
    
    # Move all files from extension folders back to current directory
    for folder in */; do
        if [ -d "$folder" ]; then
            echo "Moving files from $folder"
            mv "$folder"* . 2>/dev/null
            
            # Remove empty folder
            rmdir "$folder" 2>/dev/null
        fi
    done
    
    echo "Original state restored."
    ls -la
}

# Main menu
main_menu() {
    while true; do
        echo ""
        echo -e "${BLUE}=== Download Manager Menu ===${NC}"
        echo "1. Organize files in current directory"
        echo "2. Create test files and organize (for demonstration)"
        echo "3. Undo organization (move files back)"
        echo "4. Exit"
        echo ""
        read -p "Enter your choice [1-4]: " choice
        
        case $choice in
            1)
                organize_files
                ;;
            2)
                create_test_files
                organize_files
                ;;
            3)
                undo_organization
                ;;
            4)
                echo -e "${GREEN}Goodbye!${NC}"
                exit 0
                ;;
            *)
                echo -e "${RED}Invalid choice. Please enter 1-4.${NC}"
                ;;
        esac
    done
}

# Alternative: Simple version without menu (if preferred)
simple_organize() {
    echo "Organizing files by extension..."
    
    # Loop through all non-directory files
    for file in *; do
        [ -d "$file" ] && continue  # Skip directories
        
        # Get extension or use "no_extension"
        if [[ "$file" == *.* ]]; then
            ext="${file##*.}"
            ext=$(echo "$ext" | tr '[:upper:]' '[:lower:]')
        else
            ext="no_extension"
        fi
        
        # Skip the script itself
        [ "$file" = "$(basename "$0")" ] && continue
        
        # Create folder and move file
        mkdir -p "$ext"
        mv "$file" "$ext/" 2>/dev/null && echo "Moved: $file -> $ext/"
    done
    
    echo "Done!"
}

# Check how script was called
if [ "$1" = "--simple" ]; then
    simple_organize
else
    main_menu
fi
