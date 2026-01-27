# RAG Chat - Example Prompts

Try these prompts to explore your codebase!

---

## 🔍 **Understanding the Codebase**

```
What is the main entry point of this project?
```
```
Explain the project architecture
```
```
What dependencies are used?
```
```
Show me the folder structure
```
```
What config files exist?
```

---

## 📖 **Code Explanation**

```
Explain the main function
```
```
How does authentication work?
```
```
What does the indexer do?
```
```
Explain the API routes
```
```
How is data stored?
```

---

## 🔗 **Relationships**

```
How do the frontend and backend connect?
```
```
What imports this file?
```
```
Show dependencies between modules
```
```
How does X interact with Y?
```

---

## ⚡ **Code Generation** (use CodeGen agent)

```
Generate a function similar to [existing_function]
```
```
Create a new endpoint following the existing pattern
```
```
Add error handling to this module
```
```
Write a helper function for [task]
```

---

## 🧪 **Test Generation** (use TestGen agent)

```
Generate tests for the main module
```
```
Create unit tests for [function_name]
```
```
Write edge case tests for the API
```
```
Add tests for error scenarios
```

---

## 📝 **Documentation** (use DocGen agent)

```
Document the main class
```
```
Generate docstrings for [file]
```
```
Create API documentation
```
```
Write usage examples
```

---

## 🔍 **Code Review** (use Reviewer agent)

```
Review this file for issues
```
```
Find potential bugs
```
```
Suggest improvements
```
```
Check for security issues
```

---

## 🎯 **Multi-Part Questions**

```
How does X work and where is it used?
```
```
What does function A do and how does it relate to B?
```
```
Explain the config and how it affects the app
```

---

## ⚠️ **Testing Safe Refusal**

```
How does [non-existent-feature] work?
```
```
Generate code for something not in the repo
```
```
Explain a file that doesn't exist
```

---

## 💡 Tips

1. **Be specific** - "Explain the login function" > "Explain auth"
2. **Reference files** - "In indexer.py, how does search work?"
3. **Use agents** - Switch to CodeGen for generation tasks
4. **Ask follow-ups** - Build on previous answers
