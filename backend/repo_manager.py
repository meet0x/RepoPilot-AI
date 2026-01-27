"""
RepoPilot AI - Repository Manager
Handles repository cloning, indexing, and management.
"""

import os
import json
import shutil
import hashlib
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, field, asdict
from git import Repo, GitCommandError
import re


@dataclass
class RepoMetadata:
    """Metadata for a cloned repository."""
    name: str
    url: str
    local_path: str
    cloned_at: str
    branch: str = "main"
    file_count: int = 0
    total_size: int = 0
    languages: Dict[str, int] = field(default_factory=dict)
    last_accessed: str = ""
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> "RepoMetadata":
        return cls(**data)


class RepoManager:
    """
    Manages repository operations: clone, index, list, delete.
    """
    
    # Language detection by file extension
    LANGUAGE_MAP = {
        '.py': 'Python',
        '.js': 'JavaScript',
        '.ts': 'TypeScript',
        '.jsx': 'React JSX',
        '.tsx': 'React TSX',
        '.html': 'HTML',
        '.css': 'CSS',
        '.scss': 'SCSS',
        '.less': 'LESS',
        '.json': 'JSON',
        '.yml': 'YAML',
        '.yaml': 'YAML',
        '.md': 'Markdown',
        '.txt': 'Text',
        '.xml': 'XML',
        '.sql': 'SQL',
        '.go': 'Go',
        '.rs': 'Rust',
        '.java': 'Java',
        '.kt': 'Kotlin',
        '.swift': 'Swift',
        '.cpp': 'C++',
        '.c': 'C',
        '.h': 'C Header',
        '.hpp': 'C++ Header',
        '.cs': 'C#',
        '.rb': 'Ruby',
        '.php': 'PHP',
        '.sh': 'Shell',
        '.bash': 'Bash',
        '.zsh': 'Zsh',
        '.dockerfile': 'Dockerfile',
        '.r': 'R',
        '.scala': 'Scala',
        '.vue': 'Vue',
        '.svelte': 'Svelte',
    }
    
    # Directories to ignore
    IGNORE_DIRS = {
        '.git', 'node_modules', '__pycache__', '.venv', 'venv', 
        'env', '.env', 'dist', 'build', '.next', '.nuxt',
        'target', 'out', 'bin', 'obj', '.idea', '.vscode',
        'coverage', '.pytest_cache', '.mypy_cache', 'vendor',
    }
    
    # Files to ignore
    IGNORE_FILES = {
        '.DS_Store', 'Thumbs.db', '.gitkeep', 'package-lock.json',
        'yarn.lock', 'pnpm-lock.yaml', 'poetry.lock', 'Cargo.lock',
    }
    
    def __init__(self, base_path: Optional[str] = None):
        """
        Initialize the repository manager.
        
        Args:
            base_path: Base directory for storing cloned repos
        """
        if base_path is None:
            base_path = Path(__file__).parent.parent / "data" / "repos"
        
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        self.index_path = self.base_path.parent / "index"
        self.index_path.mkdir(parents=True, exist_ok=True)
        
        self.metadata_file = self.index_path / "repos_metadata.json"
        self._load_metadata()
    
    def _load_metadata(self):
        """Load repository metadata from disk."""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.repos = {k: RepoMetadata.from_dict(v) for k, v in data.items()}
        else:
            self.repos: Dict[str, RepoMetadata] = {}
    
    def _save_metadata(self):
        """Save repository metadata to disk."""
        data = {k: v.to_dict() for k, v in self.repos.items()}
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    
    def validate_url(self, url: str) -> Tuple[bool, str]:
        """
        Validate a git repository URL.
        
        Args:
            url: Repository URL
            
        Returns:
            (is_valid, error_message)
        """
        # GitHub URL patterns
        patterns = [
            r'^https://github\.com/[\w\-\.]+/[\w\-\.]+(?:\.git)?$',
            r'^git@github\.com:[\w\-\.]+/[\w\-\.]+(?:\.git)?$',
            r'^https://gitlab\.com/[\w\-\.]+/[\w\-\.]+(?:\.git)?$',
            r'^https://bitbucket\.org/[\w\-\.]+/[\w\-\.]+(?:\.git)?$',
            r'^https://[\w\-\.]+/[\w\-\.]+/[\w\-\.]+(?:\.git)?$',
        ]
        
        for pattern in patterns:
            if re.match(pattern, url):
                return True, ""
        
        return False, "Invalid repository URL. Please use a valid GitHub, GitLab, or Bitbucket URL."
    
    def extract_repo_name(self, url: str) -> str:
        """Extract repository name from URL."""
        # Remove .git suffix if present
        url = url.rstrip('/')
        if url.endswith('.git'):
            url = url[:-4]
        
        # Get the last part of the URL
        return url.split('/')[-1]
    
    def clone_repository(
        self, 
        url: str, 
        branch: Optional[str] = None,
        progress_callback: Optional[callable] = None
    ) -> Tuple[bool, str, Optional[RepoMetadata]]:
        """
        Clone a repository from URL.
        
        Args:
            url: Repository URL
            branch: Branch to clone (default: main/master)
            progress_callback: Optional callback for progress updates
            
        Returns:
            (success, message, metadata)
        """
        # Validate URL
        is_valid, error = self.validate_url(url)
        if not is_valid:
            return False, error, None
        
        repo_name = self.extract_repo_name(url)
        local_path = self.base_path / repo_name
        
        # Check if already cloned
        if repo_name in self.repos:
            return False, f"Repository '{repo_name}' already exists. Delete it first to re-clone.", None
        
        try:
            if progress_callback:
                progress_callback("Cloning repository...")
            
            # Clean up if path exists
            if local_path.exists():
                self._remove_readonly(local_path)
            
            # Clone with depth=1 for speed
            clone_args = {"depth": 1}
            if branch:
                clone_args["branch"] = branch
            
            repo = Repo.clone_from(url, local_path, **clone_args)
            
            if progress_callback:
                progress_callback("Analyzing repository...")
            
            # Get actual branch name
            actual_branch = repo.active_branch.name if repo.head.is_valid() else "main"
            
            # Scan repository
            file_count, total_size, languages = self._scan_repository(local_path)
            
            # Create metadata
            metadata = RepoMetadata(
                name=repo_name,
                url=url,
                local_path=str(local_path),
                cloned_at=datetime.now().isoformat(),
                branch=actual_branch,
                file_count=file_count,
                total_size=total_size,
                languages=languages,
                last_accessed=datetime.now().isoformat(),
            )
            
            self.repos[repo_name] = metadata
            self._save_metadata()
            
            if progress_callback:
                progress_callback("Complete!")
            
            return True, f"Successfully cloned '{repo_name}'", metadata
            
        except GitCommandError as e:
            return False, f"Git error: {str(e)}", None
        except Exception as e:
            # Clean up on failure
            if local_path.exists():
                self._remove_readonly(local_path)
            return False, f"Error cloning repository: {str(e)}", None
    
    def _scan_repository(self, path: Path) -> Tuple[int, int, Dict[str, int]]:
        """
        Scan repository for statistics.
        
        Returns:
            (file_count, total_size, language_counts)
        """
        file_count = 0
        total_size = 0
        languages: Dict[str, int] = {}
        
        for root, dirs, files in os.walk(path):
            # Filter ignored directories
            dirs[:] = [d for d in dirs if d not in self.IGNORE_DIRS]
            
            for filename in files:
                if filename in self.IGNORE_FILES:
                    continue
                
                file_path = Path(root) / filename
                try:
                    size = file_path.stat().st_size
                    total_size += size
                    file_count += 1
                    
                    # Detect language
                    ext = file_path.suffix.lower()
                    if ext in self.LANGUAGE_MAP:
                        lang = self.LANGUAGE_MAP[ext]
                        languages[lang] = languages.get(lang, 0) + 1
                except:
                    pass
        
        return file_count, total_size, languages
    
    def _remove_readonly(self, path: Path):
        """Remove directory with readonly files (Windows compatibility)."""
        def handle_remove_readonly(func, path, exc):
            import stat
            os.chmod(path, stat.S_IWRITE)
            func(path)
        
        shutil.rmtree(path, onerror=handle_remove_readonly)
    
    def list_repositories(self) -> List[RepoMetadata]:
        """List all cloned repositories."""
        return list(self.repos.values())
    
    def get_repository(self, name: str) -> Optional[RepoMetadata]:
        """Get metadata for a specific repository."""
        repo = self.repos.get(name)
        if repo:
            repo.last_accessed = datetime.now().isoformat()
            self._save_metadata()
        return repo
    
    def delete_repository(self, name: str) -> Tuple[bool, str]:
        """
        Delete a cloned repository.
        
        Args:
            name: Repository name
            
        Returns:
            (success, message)
        """
        if name not in self.repos:
            return False, f"Repository '{name}' not found."
        
        try:
            repo = self.repos[name]
            local_path = Path(repo.local_path)
            
            if local_path.exists():
                self._remove_readonly(local_path)
            
            # Remove index files
            index_file = self.index_path / f"{name}_index.json"
            if index_file.exists():
                index_file.unlink()
            
            del self.repos[name]
            self._save_metadata()
            
            return True, f"Successfully deleted '{name}'"
            
        except Exception as e:
            return False, f"Error deleting repository: {str(e)}"
    
    def get_files(self, name: str, extensions: Optional[List[str]] = None) -> List[str]:
        """
        Get list of files in a repository.
        
        Args:
            name: Repository name
            extensions: Optional list of extensions to filter (e.g., ['.py', '.js'])
            
        Returns:
            List of relative file paths
        """
        repo = self.repos.get(name)
        if not repo:
            return []
        
        local_path = Path(repo.local_path)
        files = []
        
        for root, dirs, filenames in os.walk(local_path):
            dirs[:] = [d for d in dirs if d not in self.IGNORE_DIRS]
            
            for filename in filenames:
                if filename in self.IGNORE_FILES:
                    continue
                
                if extensions:
                    ext = Path(filename).suffix.lower()
                    if ext not in extensions:
                        continue
                
                full_path = Path(root) / filename
                rel_path = full_path.relative_to(local_path)
                files.append(str(rel_path))
        
        return sorted(files)
    
    def read_file(self, repo_name: str, file_path: str) -> Tuple[str, str]:
        """
        Read content of a file.
        
        Args:
            repo_name: Repository name
            file_path: Relative path to file
            
        Returns:
            (content, language)
        """
        repo = self.repos.get(repo_name)
        if not repo:
            return "", "text"
        
        full_path = Path(repo.local_path) / file_path
        
        try:
            with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            ext = Path(file_path).suffix.lower()
            language = self.LANGUAGE_MAP.get(ext, 'text').lower()
            
            return content, language
            
        except Exception as e:
            return f"Error reading file: {str(e)}", "text"
    
    def search_files(
        self, 
        repo_name: str, 
        query: str,
        file_types: Optional[List[str]] = None,
        case_sensitive: bool = False,
        max_results: int = 50
    ) -> List[Dict]:
        """
        Search for text in repository files.
        
        Args:
            repo_name: Repository name
            query: Search query
            file_types: Optional file extensions to search
            case_sensitive: Case sensitive search
            max_results: Maximum results to return
            
        Returns:
            List of search results with file, line, and context
        """
        if not case_sensitive:
            query = query.lower()
        
        results = []
        files = self.get_files(repo_name, file_types)
        
        for file_path in files:
            if len(results) >= max_results:
                break
            
            content, _ = self.read_file(repo_name, file_path)
            lines = content.split('\n')
            
            for line_num, line in enumerate(lines, 1):
                check_line = line if case_sensitive else line.lower()
                
                if query in check_line:
                    results.append({
                        'file': file_path,
                        'line': line_num,
                        'content': line.strip()[:200],
                        'context': self._get_context(lines, line_num - 1, 2),
                    })
                    
                    if len(results) >= max_results:
                        break
        
        return results
    
    def _get_context(self, lines: List[str], index: int, radius: int) -> List[str]:
        """Get context lines around a match."""
        start = max(0, index - radius)
        end = min(len(lines), index + radius + 1)
        return [l.strip() for l in lines[start:end]]
    
    def get_dependencies(self, repo_name: str) -> Dict[str, List[str]]:
        """
        Analyze repository dependencies.
        
        Returns:
            Dict with dependency files and their contents
        """
        repo = self.repos.get(repo_name)
        if not repo:
            return {}
        
        local_path = Path(repo.local_path)
        deps = {}
        
        # Common dependency files
        dep_files = [
            'requirements.txt',
            'package.json',
            'Pipfile',
            'pyproject.toml',
            'Cargo.toml',
            'go.mod',
            'Gemfile',
            'composer.json',
            'pom.xml',
            'build.gradle',
        ]
        
        for dep_file in dep_files:
            file_path = local_path / dep_file
            if file_path.exists():
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    deps[dep_file] = self._parse_dependencies(dep_file, content)
                except:
                    pass
        
        return deps
    
    def _parse_dependencies(self, filename: str, content: str) -> List[str]:
        """Parse dependencies from file content."""
        deps = []
        
        if filename == 'requirements.txt':
            for line in content.split('\n'):
                line = line.strip()
                if line and not line.startswith('#'):
                    # Extract package name
                    match = re.match(r'^([a-zA-Z0-9\-_]+)', line)
                    if match:
                        deps.append(match.group(1))
        
        elif filename == 'package.json':
            try:
                data = json.loads(content)
                deps.extend(data.get('dependencies', {}).keys())
                deps.extend(data.get('devDependencies', {}).keys())
            except:
                pass
        
        return deps


# Singleton instance
_repo_manager: Optional[RepoManager] = None


def get_repo_manager() -> RepoManager:
    """Get or create the global repository manager instance."""
    global _repo_manager
    if _repo_manager is None:
        _repo_manager = RepoManager()
    return _repo_manager
