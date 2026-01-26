#!/bin/bash
# Exercise 6 - Compare two numbers

if [ $# -ne 2 ]; then
    echo "Usage: $0 <number1> <number2>"
    exit 1
fi

# Check if arguments are numbers
if ! [[ "$1" =~ ^-?[0-9]+$ ]] || ! [[ "$2" =~ ^-?[0-9]+$ ]]; then
    echo "Error: Both arguments must be integers."
    exit 1
fi

num1=$1
num2=$2

echo "Comparing $num1 and $num2:"

if [ "$num1" -eq "$num2" ]; then
    echo "$num1 is equal to $num2"
elif [ "$num1" -gt "$num2" ]; then
    echo "$num1 is greater than $num2"
else
    echo "$num1 is less than $num2"
fi

# Alternative comparison for floating point (if needed)
# echo "Comparison using bc:"
# comparison=$(echo "$num1 > $num2" | bc)
# if [ $comparison -eq 1 ]; then
#     echo "$num1 > $num2"
# elif [ "$num1" = "$num2" ]; then
#     echo "$num1 = $num2"
# else
#     echo "$num1 < $num2"
# fi
