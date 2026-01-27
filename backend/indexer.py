"""
RepoPilot AI - Enhanced Code Indexer
Creates searchable index of repository code, docs, and configs.
"""

import os
import json
import hashlib
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field, asdict
import re


@dataclass
class CodeChunk:
    """A chunk of code with metadata."""
    id: str
    file_path: str
    language: str
    chunk_type: str  # 'function', 'class', 'module', 'doc', 'config', 'readme'
    name: str
    content: str
    start_line: int
    end_line: int
    docstring: Optional[str] = None
    imports: List[str] = field(default_factory=list)
    references: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> "CodeChunk":
        return cls(**data)
    
    def token_estimate(self) -> int:
        """Estimate tokens in this chunk."""
        return len(self.content.split()) + len(self.content) // 4


class CodeIndexer:
    """
    Indexes repository code, docs, and configs for AI context.
    
    Indexes:
    - Source files (functions, classes)
    - Documentation (README, CONTRIBUTING)
    - Configs (.env, yaml, json configs)
    - Folder structure
    """
    
    # Patterns for code element detection
    PATTERNS = {
        'python': {
            'function': r'^(\s*)def\s+(\w+)\s*\((.*?)\)\s*(?:->.*?)?:',
            'class': r'^(\s*)class\s+(\w+)\s*(?:\((.*?)\))?:',
            'import': r'^(?:from\s+[\w.]+\s+)?import\s+.+',
            'docstring': r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'',
        },
        'javascript': {
            'function': r'(?:async\s+)?function\s+(\w+)\s*\((.*?)\)',
            'arrow': r'(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?\((.*?)\)\s*=>',
            'class': r'class\s+(\w+)(?:\s+extends\s+\w+)?',
            'import': r'^import\s+.+|^const\s+\{.*\}\s*=\s*require',
        },
        'typescript': {
            'function': r'(?:async\s+)?function\s+(\w+)\s*(?:<.*?>)?\s*\((.*?)\)',
            'arrow': r'(?:const|let|var)\s+(\w+)\s*(?::\s*\w+)?\s*=\s*(?:async\s+)?\((.*?)\)\s*=>',
            'class': r'class\s+(\w+)(?:<.*?>)?(?:\s+extends\s+\w+)?(?:\s+implements\s+\w+)?',
            'interface': r'interface\s+(\w+)(?:<.*?>)?',
            'type': r'type\s+(\w+)(?:<.*?>)?\s*=',
            'import': r'^import\s+.+',
        },
    }
    
    # Map file extensions to language
    EXT_TO_LANG = {
        '.py': 'python',
        '.js': 'javascript',
        '.jsx': 'javascript',
        '.ts': 'typescript',
        '.tsx': 'typescript',
        '.java': 'java',
        '.go': 'go',
        '.rs': 'rust',
        '.cpp': 'cpp',
        '.c': 'c',
        '.rb': 'ruby',
        '.php': 'php',
    }
    
    # Documentation files to index
    DOC_FILES = {
        'readme.md', 'readme.txt', 'readme',
        'contributing.md', 'contributing.txt',
        'changelog.md', 'changelog.txt',
        'license', 'license.md', 'license.txt',
        'docs.md', 'documentation.md',
    }
    
    # Config files to index
    CONFIG_FILES = {
        '.env', '.env.example', '.env.local',
        'config.json', 'config.yaml', 'config.yml',
        'settings.json', 'settings.yaml', 'settings.py',
        'package.json', 'pyproject.toml', 'setup.py',
        'requirements.txt', 'cargo.toml', 'go.mod',
        'tsconfig.json', 'vite.config.js', 'webpack.config.js',
        '.eslintrc', '.prettierrc', 'babel.config.js',
        'docker-compose.yml', 'dockerfile',
    }
    
    def __init__(self, index_path: Optional[str] = None):
        if index_path is None:
            index_path = Path(__file__).parent.parent / "data" / "index"
        
        self.index_path = Path(index_path)
        self.index_path.mkdir(parents=True, exist_ok=True)
    
    def index_repository(
        self, 
        repo_name: str, 
        repo_path: str,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, any]:
        """Index a repository for AI context."""
        repo_path = Path(repo_path)
        chunks: List[CodeChunk] = []
        
        # Index source files
        source_files = self._get_source_files(repo_path)
        total = len(source_files)
        
        for i, file_path in enumerate(source_files):
            if progress_callback:
                progress_callback(f"Indexing {i+1}/{total}: {file_path.name}")
            
            try:
                file_chunks = self._index_source_file(file_path, repo_path)
                chunks.extend(file_chunks)
            except Exception as e:
                print(f"Error indexing {file_path}: {e}")
        
        # Index documentation files
        doc_files = self._get_doc_files(repo_path)
        for file_path in doc_files:
            if progress_callback:
                progress_callback(f"Indexing doc: {file_path.name}")
            try:
                doc_chunk = self._index_doc_file(file_path, repo_path)
                if doc_chunk:
                    chunks.append(doc_chunk)
            except Exception as e:
                print(f"Error indexing doc {file_path}: {e}")
        
        # Index config files
        config_files = self._get_config_files(repo_path)
        for file_path in config_files:
            if progress_callback:
                progress_callback(f"Indexing config: {file_path.name}")
            try:
                config_chunk = self._index_config_file(file_path, repo_path)
                if config_chunk:
                    chunks.append(config_chunk)
            except Exception as e:
                print(f"Error indexing config {file_path}: {e}")
        
        # Index folder structure
        structure_chunk = self._index_folder_structure(repo_path)
        if structure_chunk:
            chunks.append(structure_chunk)
        
        # Save index
        index_file = self.index_path / f"{repo_name}_index.json"
        index_data = {
            'repo_name': repo_name,
            'repo_path': str(repo_path),
            'chunk_count': len(chunks),
            'chunks': [c.to_dict() for c in chunks],
        }
        
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(index_data, f, indent=2)
        
        # Build stats
        stats = {
            'files_indexed': len(source_files) + len(doc_files) + len(config_files),
            'chunks_created': len(chunks),
            'by_type': {},
            'by_language': {},
        }
        
        for chunk in chunks:
            stats['by_type'][chunk.chunk_type] = stats['by_type'].get(chunk.chunk_type, 0) + 1
            stats['by_language'][chunk.language] = stats['by_language'].get(chunk.language, 0) + 1
        
        return stats
    
    def _get_source_files(self, repo_path: Path) -> List[Path]:
        """Get all source code files."""
        files = []
        ignore_dirs = {
            '.git', 'node_modules', '__pycache__', '.venv', 'venv',
            'dist', 'build', '.next', 'target', 'vendor',
        }
        
        for root, dirs, filenames in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ignore_dirs]
            
            for filename in filenames:
                ext = Path(filename).suffix.lower()
                if ext in self.EXT_TO_LANG:
                    files.append(Path(root) / filename)
        
        return files
    
    def _get_doc_files(self, repo_path: Path) -> List[Path]:
        """Get all documentation files."""
        files = []
        
        for root, dirs, filenames in os.walk(repo_path):
            # Skip common non-doc directories
            dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '__pycache__', '.venv'}]
            
            for filename in filenames:
                if filename.lower() in self.DOC_FILES:
                    files.append(Path(root) / filename)
        
        return files
    
    def _get_config_files(self, repo_path: Path) -> List[Path]:
        """Get all config files."""
        files = []
        
        for root, dirs, filenames in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '__pycache__'}]
            
            for filename in filenames:
                if filename.lower() in self.CONFIG_FILES:
                    files.append(Path(root) / filename)
        
        return files
    
    def _index_source_file(self, file_path: Path, repo_path: Path) -> List[CodeChunk]:
        """Index a source code file."""
        chunks = []
        
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        if not content.strip():
            return []
        
        rel_path = str(file_path.relative_to(repo_path))
        ext = file_path.suffix.lower()
        language = self.EXT_TO_LANG.get(ext, 'unknown')
        
        # Create module-level chunk
        module_chunk = CodeChunk(
            id=self._make_id(rel_path, 'module', 'module'),
            file_path=rel_path,
            language=language,
            chunk_type='module',
            name=file_path.stem,
            content=content[:2000] if len(content) > 2000 else content,
            start_line=1,
            end_line=content.count('\n') + 1,
            imports=self._extract_imports(content, language),
        )
        chunks.append(module_chunk)
        
        # Extract functions and classes
        if language in self.PATTERNS:
            patterns = self.PATTERNS[language]
            lines = content.split('\n')
            
            for pattern_type in ['function', 'arrow', 'class', 'interface', 'type']:
                if pattern_type in patterns:
                    chunks.extend(self._extract_elements(
                        lines, rel_path, language, patterns[pattern_type], 
                        'function' if pattern_type in ['function', 'arrow'] else pattern_type
                    ))
        
        return chunks
    
    def _index_doc_file(self, file_path: Path, repo_path: Path) -> Optional[CodeChunk]:
        """Index a documentation file."""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        if not content.strip():
            return None
        
        rel_path = str(file_path.relative_to(repo_path))
        
        # Extract sections from markdown
        sections = self._extract_md_sections(content)
        
        return CodeChunk(
            id=self._make_id(rel_path, 'doc', file_path.stem),
            file_path=rel_path,
            language='markdown',
            chunk_type='doc',
            name=file_path.stem.upper(),
            content=content[:4000],  # Larger limit for docs
            start_line=1,
            end_line=content.count('\n') + 1,
            references=sections,
        )
    
    def _extract_md_sections(self, content: str) -> List[str]:
        """Extract markdown section headers."""
        sections = []
        for match in re.finditer(r'^#{1,3}\s+(.+)$', content, re.MULTILINE):
            sections.append(match.group(1).strip())
        return sections[:20]
    
    def _index_config_file(self, file_path: Path, repo_path: Path) -> Optional[CodeChunk]:
        """Index a configuration file."""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        if not content.strip():
            return None
        
        rel_path = str(file_path.relative_to(repo_path))
        ext = file_path.suffix.lower()
        
        # Determine language
        lang_map = {
            '.json': 'json',
            '.yaml': 'yaml',
            '.yml': 'yaml',
            '.toml': 'toml',
            '.py': 'python',
            '.js': 'javascript',
            '.txt': 'text',
        }
        language = lang_map.get(ext, 'text')
        
        # Extract keys/variables for configs
        keys = self._extract_config_keys(content, file_path.name)
        
        return CodeChunk(
            id=self._make_id(rel_path, 'config', file_path.name),
            file_path=rel_path,
            language=language,
            chunk_type='config',
            name=file_path.name,
            content=content[:2000],
            start_line=1,
            end_line=content.count('\n') + 1,
            references=keys,
        )
    
    def _extract_config_keys(self, content: str, filename: str) -> List[str]:
        """Extract key names from config files."""
        keys = []
        
        # .env style
        if '.env' in filename.lower():
            for match in re.finditer(r'^([A-Z_][A-Z0-9_]*)=', content, re.MULTILINE):
                keys.append(match.group(1))
        
        # JSON style
        elif filename.endswith('.json'):
            for match in re.finditer(r'"([^"]+)":', content):
                keys.append(match.group(1))
        
        # YAML style
        elif filename.endswith(('.yaml', '.yml')):
            for match in re.finditer(r'^(\w+):', content, re.MULTILINE):
                keys.append(match.group(1))
        
        return keys[:30]
    
    def _index_folder_structure(self, repo_path: Path) -> Optional[CodeChunk]:
        """Index the folder structure."""
        structure_lines = []
        
        ignore_dirs = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', 'dist', 'build'}
        
        def build_tree(path: Path, prefix: str = "", depth: int = 0):
            if depth > 3:  # Limit depth
                return
            
            try:
                entries = sorted(path.iterdir(), key=lambda x: (not x.is_dir(), x.name))
            except PermissionError:
                return
            
            for i, entry in enumerate(entries[:20]):  # Limit entries per level
                if entry.name in ignore_dirs or entry.name.startswith('.'):
                    continue
                
                is_last = i == len(entries) - 1
                connector = "└── " if is_last else "├── "
                
                structure_lines.append(f"{prefix}{connector}{entry.name}")
                
                if entry.is_dir():
                    extension = "    " if is_last else "│   "
                    build_tree(entry, prefix + extension, depth + 1)
        
        build_tree(repo_path)
        
        if not structure_lines:
            return None
        
        content = "Repository Structure:\n" + "\n".join(structure_lines[:100])
        
        return CodeChunk(
            id=self._make_id("structure", "structure", "tree"),
            file_path="<repository>",
            language='text',
            chunk_type='structure',
            name='Folder Structure',
            content=content,
            start_line=1,
            end_line=len(structure_lines),
        )
    
    def _extract_elements(
        self, 
        lines: List[str], 
        file_path: str, 
        language: str,
        pattern: str,
        element_type: str
    ) -> List[CodeChunk]:
        """Extract code elements using regex pattern."""
        chunks = []
        content_str = '\n'.join(lines)
        
        for match in re.finditer(pattern, content_str, re.MULTILINE):
            start_pos = match.start()
            start_line = content_str[:start_pos].count('\n') + 1
            
            end_line = self._find_element_end(lines, start_line - 1, language)
            
            groups = match.groups()
            name = groups[1] if len(groups) > 1 and groups[1] else groups[0] if groups else 'unknown'
            if isinstance(name, str):
                name = name.strip()
            
            element_content = '\n'.join(lines[start_line-1:end_line])
            
            # Extract docstring
            docstring = None
            if language == 'python':
                doc_match = re.search(r'^\s*"""([\s\S]*?)"""|^\s*\'\'\'([\s\S]*?)\'\'\'', 
                                     element_content, re.MULTILINE)
                if doc_match:
                    docstring = (doc_match.group(1) or doc_match.group(2) or "").strip()
            
            chunk = CodeChunk(
                id=self._make_id(file_path, element_type, name),
                file_path=file_path,
                language=language,
                chunk_type=element_type,
                name=name,
                content=element_content,
                start_line=start_line,
                end_line=end_line,
                docstring=docstring,
            )
            chunks.append(chunk)
        
        return chunks
    
    def _find_element_end(self, lines: List[str], start_idx: int, language: str) -> int:
        """Find the end line of a code element."""
        if start_idx >= len(lines):
            return start_idx + 1
        
        initial_line = lines[start_idx]
        initial_indent = len(initial_line) - len(initial_line.lstrip())
        
        if language == 'python':
            for i in range(start_idx + 1, len(lines)):
                line = lines[i]
                if line.strip():
                    current_indent = len(line) - len(line.lstrip())
                    if current_indent <= initial_indent:
                        return i
            return len(lines)
        
        # Bracket languages
        bracket_count = 0
        found_open = False
        
        for i in range(start_idx, len(lines)):
            line = lines[i]
            bracket_count += line.count('{') - line.count('}')
            
            if '{' in line:
                found_open = True
            
            if found_open and bracket_count <= 0:
                return i + 1
        
        return len(lines)
    
    def _extract_imports(self, content: str, language: str) -> List[str]:
        """Extract import statements from code."""
        imports = []
        
        if language in self.PATTERNS and 'import' in self.PATTERNS[language]:
            pattern = self.PATTERNS[language]['import']
            for match in re.finditer(pattern, content, re.MULTILINE):
                imports.append(match.group(0).strip())
        
        return imports[:20]
    
    def _make_id(self, file_path: str, chunk_type: str, name: str) -> str:
        """Generate unique ID for a chunk."""
        key = f"{file_path}:{chunk_type}:{name}"
        return hashlib.md5(key.encode()).hexdigest()[:12]
    
    def load_index(self, repo_name: str) -> Optional[Dict]:
        """Load an existing index."""
        index_file = self.index_path / f"{repo_name}_index.json"
        
        if not index_file.exists():
            return None
        
        with open(index_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_chunks(self, repo_name: str) -> List[CodeChunk]:
        """Get all chunks for a repository."""
        index = self.load_index(repo_name)
        if not index:
            return []
        
        return [CodeChunk.from_dict(c) for c in index.get('chunks', [])]
    
    def search_chunks(
        self, 
        repo_name: str, 
        query: str,
        chunk_types: Optional[List[str]] = None,
        languages: Optional[List[str]] = None,
        top_k: int = 10
    ) -> List[CodeChunk]:
        """
        Search chunks by content, name, or references.
        Uses keyword matching for relevance.
        """
        chunks = self.get_chunks(repo_name)
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        scored_chunks = []
        
        for chunk in chunks:
            # Apply filters
            if chunk_types and chunk.chunk_type not in chunk_types:
                continue
            if languages and chunk.language not in languages:
                continue
            
            # Calculate relevance score
            score = 0
            
            # Name matching (highest weight)
            if query_lower in chunk.name.lower():
                score += 10
            for word in query_words:
                if word in chunk.name.lower():
                    score += 3
            
            # Content matching
            content_lower = chunk.content.lower()
            for word in query_words:
                if len(word) > 2 and word in content_lower:
                    score += 1
            
            # Docstring matching
            if chunk.docstring:
                doc_lower = chunk.docstring.lower()
                for word in query_words:
                    if word in doc_lower:
                        score += 2
            
            # References matching
            for ref in chunk.references:
                if query_lower in ref.lower():
                    score += 2
            
            # Boost certain chunk types
            if chunk.chunk_type in ['function', 'class']:
                score *= 1.2
            elif chunk.chunk_type in ['doc', 'readme']:
                score *= 1.1
            
            if score > 0:
                scored_chunks.append((score, chunk))
        
        # Sort by score and return top k
        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        return [chunk for _, chunk in scored_chunks[:top_k]]
    
    def get_context_for_query(
        self, 
        repo_name: str, 
        query: str,
        max_tokens: int = 4000
    ) -> str:
        """Get relevant code context for an AI query."""
        chunks = self.search_chunks(repo_name, query, top_k=20)
        
        if not chunks:
            return "No relevant code found in the repository."
        
        context_parts = []
        total_tokens = 0
        
        for chunk in chunks:
            chunk_tokens = chunk.token_estimate()
            
            if total_tokens + chunk_tokens > max_tokens:
                break
            
            part = f"### {chunk.file_path} ({chunk.chunk_type}: {chunk.name})\n"
            part += f"Lines {chunk.start_line}-{chunk.end_line}\n"
            part += f"```{chunk.language}\n{chunk.content}\n```\n"
            
            if chunk.docstring:
                part += f"Documentation: {chunk.docstring[:200]}\n"
            
            context_parts.append(part)
            total_tokens += chunk_tokens
        
        return "\n".join(context_parts)


# Singleton instance
_indexer: Optional[CodeIndexer] = None


def get_indexer() -> CodeIndexer:
    """Get or create the global indexer instance."""
    global _indexer
    if _indexer is None:
        _indexer = CodeIndexer()
    return _indexer
