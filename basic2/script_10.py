# Create a summary of all files created
import os
from pathlib import Path

def get_file_info():
    files_created = []
    
    # Get all files in current directory and subdirectories
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith(('.py', '.json', '.txt', '.md', '.template')):
                file_path = os.path.join(root, file)
                file_size = os.path.getsize(file_path)
                files_created.append({
                    'path': file_path,
                    'size': file_size,
                    'type': Path(file).suffix
                })
    
    return files_created

files_info = get_file_info()

print("🎉 AI CLI Agent Creation Complete!")
print("=" * 50)
print(f"Total files created: {len(files_info)}")
print()

# Group by directory
directories = {}
for file_info in files_info:
    dir_name = os.path.dirname(file_info['path'])
    if dir_name not in directories:
        directories[dir_name] = []
    directories[dir_name].append(file_info)

# Print directory structure
for dir_name, files in sorted(directories.items()):
    print(f"📁 {dir_name if dir_name else '.'}/")
    for file_info in sorted(files, key=lambda x: x['path']):
        filename = os.path.basename(file_info['path'])
        size_kb = file_info['size'] / 1024
        print(f"   📄 {filename} ({size_kb:.1f} KB)")
    print()

# Calculate total size
total_size = sum(f['size'] for f in files_info)
print(f"📊 Total size: {total_size / 1024:.1f} KB")

print("\n🚀 Next Steps:")
print("1. Install dependencies: pip install -r requirements.txt")
print("2. Copy .env.template to .env and add your API keys")
print("3. Run: python main.py --interactive")
print("4. Or try: python main.py 'List the files in the current directory'")
print("\n📚 Read README.md and TOOLS_GUIDE.md for detailed documentation!")