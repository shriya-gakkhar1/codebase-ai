from git import Repo
import os

def clone_repo(repo_url: str, repo_name: str):
    base_path = "data/repos"
    path = os.path.join(base_path, repo_name)

    # ✅ Ensure folders exist
    os.makedirs(base_path, exist_ok=True)

    # Avoid recloning
    if os.path.exists(path):
        print("Repo already exists:", path)
        return path

    print("Cloning repo into:", path)
    Repo.clone_from(repo_url, path)
    return path