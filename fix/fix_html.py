
file_path = 'templates/details.html'
with open(file_path, 'r') as f:
    lines = f.readlines()

# Remove lines 250-257 (indices 249-256)
# lines are 0-indexed. Line 250 is index 249.
# We want to keep up to index 248 (line 249).
# We want to resume at index 257 (line 258).

new_lines = lines[:249] + lines[257:]

with open(file_path, 'w') as f:
    f.writelines(new_lines)

print("Fixed details.html")
