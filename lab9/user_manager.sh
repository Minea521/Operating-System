#!/bin/bash
# User Management Script
# Creates users, groups, and sets up directories with proper permissions

# Function to check if group exists
check_group_exists() {
    if getent group "$1" > /dev/null 2>&1; then
        return 0  # Group exists
    else
        return 1  # Group doesn't exist
    fi
}

# Function to check if user exists
check_user_exists() {
    if id "$1" > /dev/null 2>&1; then
        return 0  # User exists
    else
        return 1  # User doesn't exist
    fi
}

# Function to create a new group
create_group() {
    while true; do
        read -p "Enter new group name: " groupname
        
        # Check if group name is empty
        if [ -z "$groupname" ]; then
            echo "Error: Group name cannot be empty."
            continue
        fi
        
        # Check if group already exists
        if check_group_exists "$groupname"; then
            echo "Error: Group '$groupname' already exists. Please try another name."
        else
            # Create the group
            sudo groupadd "$groupname"
            if [ $? -eq 0 ]; then
                echo "Group '$groupname' created successfully."
                break
            else
                echo "Error: Failed to create group '$groupname'. Please try again."
            fi
        fi
    done
}

# Function to create a new user
create_user() {
    while true; do
        read -p "Enter new username: " username
        
        # Check if username is empty
        if [ -z "$username" ]; then
            echo "Error: Username cannot be empty."
            continue
        fi
        
        # Check if user already exists
        if check_user_exists "$username"; then
            echo "Error: User '$username' already exists. Please try another name."
        else
            # Create the user with the group as primary group
            sudo useradd -m -g "$groupname" -s /bin/bash "$username"
            if [ $? -eq 0 ]; then
                echo "User '$username' created successfully."
                break
            else
                echo "Error: Failed to create user '$username'. Please try again."
            fi
        fi
    done
}

# Function to set user password
set_password() {
    echo "Setting password for user: $username"
    sudo passwd "$username"
}

# Function to create and setup user directory
setup_directory() {
    # Create directory at root with username
    userdir="/$username"
    
    echo "Creating directory: $userdir"
    sudo mkdir -p "$userdir"
    
    # Set ownership to user and group
    echo "Setting ownership to $username:$groupname"
    sudo chown "$username:$groupname" "$userdir"
    
    # Set permissions: full control for owner and group
    # 770 = rwxrwx--- (owner: rwx, group: rwx, others: ---)
    echo "Setting permissions to 770"
    sudo chmod 770 "$userdir"
    
    # Set sticky bit to ensure only owner can delete files
    # 1770 = rwxrwx--t (sticky bit set)
    echo "Setting sticky bit (only owner can delete files)"
    sudo chmod +t "$userdir"
    sudo chmod 1770 "$userdir"
    
    echo "Directory setup complete."
    echo "Final permissions: $(ls -ld "$userdir")"
}

# Main script execution
echo "=== User Management System ==="
echo "This script will create a new group, user, and setup their directory."

# Create group
create_group

# Create user
create_user

# Set password
set_password

# Setup directory
setup_directory

echo "=== Setup Complete ==="
echo "User: $username"
echo "Group: $groupname"
echo "Home Directory: /home/$username"
echo "User Directory: /$username"
echo "To login as this user: sudo su - $username"
