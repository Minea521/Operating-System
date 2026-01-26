#!/bin/bash
# Exercise 4 - Interactive file type checker

echo "Please enter a file or directory name:"
read filename

if [ -z "$filename" ]; then
    echo "No filename entered!"
    exit 1
fi

if [ -f "$filename" ]; then
    echo "$filename is a regular file."
elif [ -d "$filename" ]; then
    echo "$filename is a directory."
elif [ -e "$filename" ]; then
    echo "$filename exists but is neither a regular file nor a directory."
else
    echo "$filename does not exist."
fi
