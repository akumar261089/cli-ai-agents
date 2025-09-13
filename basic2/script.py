# Let's create the comprehensive Python AI CLI agent
# First, I'll create the directory structure and main files

import os
import json

# Create directory structure
directories = [
    "prompts",
    "tools", 
    "config",
    "utils"
]

for directory in directories:
    os.makedirs(directory, exist_ok=True)
    print(f"Created directory: {directory}")

print("Directory structure created successfully!")