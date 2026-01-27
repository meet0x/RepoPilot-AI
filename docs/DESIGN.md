# RepoPilot AI - System Design (HIGH LEVEL)

> **Constraint**: RAG-based reasoning only. No automatic code execution or external static-analysis tools.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER QUERY                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              3. QUERY DECOMPOSITION                              │
│   Break complex queries → Sub-queries → Combine results          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              1. INGEST & INDEX                                   │
│   Source files │ Folder layout │ Imports │ Configs │ READMEs    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              2. GROUNDED RAG                                     │
│   Retrieve context → Ground answer → Cite sources                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              6. HALLUCINATION CONTROL                            │
│   Detect missing info → Refuse if insufficient → Explain gaps    │
└─────────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    ▼                   ▼
┌─────────────────────────┐   ┌─────────────────────────┐
│ 4. GUIDED GENERATION    │   │ 5. EXPLAINABILITY       │
│ Code/Tests on request   │   │ What, Why, Patterns,    │
│ Follow repo patterns    │   │ Risks, Assumptions      │
└─────────────────────────┘   └─────────────────────────┘
                    │                   │
                    └─────────┬─────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FINAL RESPONSE                             │
│   Answer + Citations + Confidence + Explanation                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 1. Ingest & Index

**Purpose**: Parse and index all repository content for retrieval.

### What Gets Indexed

| Category | Content |
|----------|---------|
| **Source Files** | Functions, classes, methods with docstrings |
| **Folder Layout** | Directory structure, module organization |
| **Imports/Deps** | Import statements, package.json, requirements.txt |
| **Configs** | .env, config files, settings modules |
| **Documentation** | README.md, CONTRIBUTING.md, docs/ folder |

### Index Structure

```
CodeChunk:
  - id: unique hash
  - file_path: relative path
  - chunk_type: function|class|module|config|doc
  - name: identifier
  - content: actual code/text
  - start_line, end_line
  - imports: list of imports
  - docstring: extracted docs
```

### Implementation

- On clone: Automatically index entire repository
- Chunk size: ~500-2000 tokens per chunk
- Update: Re-index on file changes

---

## 2. Grounded RAG

**Purpose**: All answers MUST be grounded in repository content.

### Grounding Rules

1. **Only answer from context** - No external knowledge about specific repo
2. **Always cite sources** - File path + line numbers
3. **State limitations** - "I cannot find this in the repository"
4. **No invention** - Never make up code that doesn't exist

### Response Format

```
Answer: [Grounded response]
Sources:
  - auth.py:L45-67 (login function)
  - config/settings.py:L12-18
Confidence: HIGH | MEDIUM | LOW
```

### Confidence Scoring

| Level | Criteria |
|-------|----------|
| HIGH | 3+ relevant chunks, direct match to query |
| MEDIUM | 1-2 chunks, partial relevance |
| LOW | No direct matches, inference required |

---

## 3. Query Decomposition

**Purpose**: Break complex queries into answerable sub-queries.

### Process

```
Input: "How does auth work and what database does it use?"

Decomposition:
  1. "How does authentication work?" → auth.py context
  2. "What database is configured?" → config/db context
  3. "How do auth and database connect?" → combine findings

Output: Combined answer with merged citations
```

### Query Types

| Type | Handling |
|------|----------|
| **Single topic** | Direct retrieval |
| **Multi-topic** | Decompose → retrieve each → combine |
| **Ambiguous** | Ask clarification OR show options |

---

## 4. Guided Generation

**Purpose**: Generate code/tests ONLY when explicitly requested AND patterns exist.

### Generation Rules

1. **Explicit request required** - "Generate", "Create", "Write" keywords
2. **Pattern matching** - Must find similar code to follow
3. **Style alignment** - Match naming, formatting, structure
4. **Warnings included** - Note any assumptions made

### Code Generation Flow

```
1. Detect generation request
2. Search for similar patterns in repo
3. If patterns found:
   - Generate following patterns
   - Add disclaimer: "Generated based on patterns in X"
4. If no patterns:
   - REFUSE: "Cannot find patterns to follow"
   - Suggest: "Add example or specify requirements"
```

### Test Generation

- Only generate if test framework detected (pytest, jest, etc.)
- Follow existing test file structure
- Match fixture patterns
- Include edge cases based on code analysis

---

## 5. Explainability

**Purpose**: Explain every answer with full transparency.

### Explanation Components

| Component | Description |
|-----------|-------------|
| **Files Referenced** | Which files contributed to answer |
| **Why This Answer** | Reasoning chain from query to response |
| **Patterns Followed** | Coding conventions, naming styles |
| **Assumptions Made** | What was inferred vs. directly stated |
| **Missing Information** | What couldn't be found |
| **Risks/Uncertainty** | Potential issues with the answer |

### Example

```
📖 Explanation
├── Files: auth.py, models/user.py
├── Why: Found login() matching "authentication"
├── Patterns: Flask route decorators, SQLAlchemy ORM
├── Assumptions: Database is PostgreSQL (from config)
├── Missing: No logout implementation found
└── Risks: Session handling not verified
```

---

## 6. Hallucination Control & Safe Refusal

**Purpose**: Detect missing info and refuse to fabricate.

### Detection Triggers

| Trigger | Response |
|---------|----------|
| No matching chunks | "I cannot find this in the repository" |
| Conflicting info | "Found conflicting information in X and Y" |
| Partial context | "I found X but not Y, which is needed" |
| Outside scope | "This question requires external knowledge" |

### Refusal Format

```
🛑 Cannot Answer With Confidence

I don't have enough information to answer this accurately.

❌ Missing:
  - No database configuration files found
  - No connection handling in codebase

💡 Try instead:
  - "What files exist in config/"
  - "Show me all environment variables"
```

### Safety Checks

1. **Context sufficiency** - Enough relevant chunks?
2. **Consistency check** - Do sources agree?
3. **Scope validation** - Is this answerable from repo?
4. **Generation safety** - Can patterns be followed?

---

## Data Flow Summary

```
Query → Decompose → Retrieve → Ground → [Generate?] → Explain → Respond
          │            │          │         │            │
          │            │          │         │            └── Risks, Assumptions
          │            │          │         └── Only if requested + patterns
          │            │          └── Cite sources, check confidence
          │            └── Search chunks by relevance
          └── Split complex into sub-queries
```

---

## Implementation Files

| Component | File |
|-----------|------|
| Ingest & Index | `backend/indexer.py` |
| Grounded RAG | `frontend/pages/3_chat.py` |
| Query Decomposition | Prompt engineering in chat |
| Guided Generation | Agent system prompts |
| Explainability | UI components in chat |
| Hallucination Control | Confidence scoring + refusal UI |
