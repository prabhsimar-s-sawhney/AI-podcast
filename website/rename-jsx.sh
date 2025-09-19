#!/bin/bash
set -e

echo "🔍 Scanning for .js files with JSX syntax..."

# Find all .js files under src/
find ./src -type f -name "*.js" | while read -r file; do
  if grep -qE '<[A-Za-z0-9]' "$file"; then
    new_file="${file%.js}.jsx"
    echo "📄 Renaming: $file → $new_file"
    mv "$file" "$new_file"
  fi
done

echo "✅ JSX-containing .js files have been renamed to .jsx"
