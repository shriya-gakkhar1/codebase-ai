import os

# Only read useful code files
EXTENSIONS = [
    ".py", ".js", ".ts", ".java", ".cpp", ".c",
    ".jsx", ".tsx", ".json"
]

def load_code_files(repo_path):
    code_files = []

    print("Scanning repo path:", repo_path)   # ✅ DEBUG

    for root, dirs, files in os.walk(repo_path):

        # ❗ Skip useless folders
        dirs[:] = [d for d in dirs if d not in ["node_modules", ".git", "venv", "__pycache__"]]

        print("Entering folder:", root)  # ✅ DEBUG

        for file in files:
            if any(file.endswith(ext) for ext in EXTENSIONS):

                full_path = os.path.join(root, file)

                try:
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()

                        code_files.append({
                            "path": full_path,
                            "content": content
                        })

                except Exception as e:
                    print(f"Error reading {full_path}: {e}")

    print("Total files collected:", len(code_files))  # ✅ DEBUG

    return code_files