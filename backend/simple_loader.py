"""
Simple Repository Loader
Clones repositories and reads files for context injection.
"""

import os
from pathlib import Path
from git import Repo
import shutil

def clone_repo(url: str, target_dir: str):
    """Clone a repository to the target directory."""
    target_path = Path(target_dir)
    
    # Remove if exists
    if target_path.exists():
        def handle_remove_readonly(func, path, exc):
            import stat
            os.chmod(path, stat.S_IWRITE)
            func(path)
        shutil.rmtree(target_path, onerror=handle_remove_readonly)
    
    # Clone
    Repo.clone_from(url, target_path, depth=1)
    return target_path

def get_repo_files(repo_path: str):
    """Get a list of text files in the repository."""
    repo_path = Path(repo_path)
    text_extensions = {
        '.py', '.js', '.ts', '.jsx', '.tsx', '.html', '.css', '.md', 
        '.json', '.yml', '.yaml', '.xml', '.env', '.txt',
        '.c', '.cpp', '.h', '.hpp', '.java', '.go', '.rs', '.php', '.rb'
    }
    
    files_list = []
    
    for root, dirs, files in os.walk(repo_path):
        # Skip hidden directories
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        
        for file in files:
            if file.startswith('.'):
                continue
                
            _, ext = os.path.splitext(file)
            if ext.lower() in text_extensions:
                full_path = Path(root) / file
                rel_path = full_path.relative_to(repo_path)
                files_list.append(str(rel_path))
                
    return sorted(files_list)

def read_file_content(repo_path: str, file_rel_path: str):
    """Read content of a specific file."""
    full_path = Path(repo_path) / file_rel_path
    try:
        with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"
