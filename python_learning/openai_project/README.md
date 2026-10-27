# OpenAI API Project - Topic to Markdown Generator

A simple Python project that takes a topic name and generates detailed GitHub-flavored markdown documentation using OpenAI API.

## 📁 Folder Structure

```
openai_project/
├── prompts/                    # Store your topic and prompt files here
│   ├── system_prompt.txt      # System prompt for AI behavior
│   ├── sample_prompt.txt      # Sample topic
│   ├── event_loop_python.txt  # Another example
│   └── gil_python.txt         # Another example
├── openai_api/                # OpenAI API client module
│   ├── __init__.py
│   └── client.py
├── responses/                 # Generated markdown files (auto-created)
├── main.py                    # Main script
├── requirements.txt           # Python dependencies
├── .env.example              # Example environment variables
└── README.md                 # This file
```

## 🎯 Features

1. **Topic-based prompts** - Just provide a topic name
2. **GitHub-flavored markdown** - Responses formatted for GitHub README files
3. **Automatic file naming** - Saves with topic name + timestamp
4. **Well-structured output** - Includes headings, code blocks, tables, etc.
5. **Easy to use** - Simple workflow

## 🚀 Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up your OpenAI API key:**
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and add your actual OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```

## 📝 Usage

### Quick Start

1. **Create a topic file** in the `prompts/` folder:
   ```bash
   echo "Async/Await in Python" > prompts/my_topic.txt
   ```

2. **Run the script:**
   ```bash
   python main.py
   ```

3. **Find your markdown** in the `responses/` folder!

### Example Topics

The project includes sample topics:
- `sample_prompt.txt` - Reference Counting in Python
- `event_loop_python.txt` - Event Loop in Python Asyncio
- `gil_python.txt` - Global Interpreter Lock (GIL) in Python

### Change Topic File

Edit `main.py` and modify the topic file name:

```python
topic_file = "gil_python.txt"  # Change this to your topic file
```

## 📄 Output Format

The generated markdown includes:
- ✅ Clear hierarchical headings (H1, H2, H3...)
- ✅ Code examples with syntax highlighting
- ✅ Bullet points and numbered lists
- ✅ Tables for comparisons
- ✅ Blockquotes for important notes
- ✅ Proper formatting for GitHub

Example output filename: `reference_counting_in_python_20260303_143022.md`

## 🔧 Customization

### Change the OpenAI model

Edit `main.py`:

```python
response = client.get_markdown_explanation(
    topic=topic,
    model="gpt-4",              # Change to gpt-4 or other models
    temperature=0.5,            # Lower = more focused, Higher = more creative
    max_tokens=3000            # Adjust response length
)
```

### Customize the system prompt

Edit `prompts/system_prompt.txt` to change how the AI formats the markdown:

```txt
You are a technical documentation expert specializing in Python.
Create detailed explanations with:
- Clear examples
- Performance considerations
- Common pitfalls
- Best practices

Format everything in GitHub-flavored Markdown.
```

## 📦 Requirements

- Python 3.7+
- openai>=1.0.0
- python-dotenv>=1.0.0

## 🔒 Security

**Never commit your `.env` file to version control!**

Add to `.gitignore`:
```
.env
responses/
```

## 📖 Example Run

```bash
$ python main.py
============================================================
OpenAI API Call Script
============================================================
✓ OpenAI client initialized successfully

📋 Loading system prompt...
✓ System prompt loaded (512 characters)

📄 Loading topic from: sample_prompt.txt
✓ Topic loaded: Reference Counting in Python

🤖 Calling OpenAI API to generate markdown documentation...
✓ Markdown response received (2847 characters)

💾 Saving markdown response...
✓ Markdown saved to: responses/reference_counting_in_python_20260303_143022.md

📝 Markdown preview:
------------------------------------------------------------
# Reference Counting in Python

## What is Reference Counting?

Reference counting is a memory management technique...

## How It Works

...
------------------------------------------------------------

✨ Done!
```

## 💡 Use Cases

- Generate technical documentation for your notes
- Create README files for GitHub projects
- Build a knowledge base with consistent formatting
- Learn new concepts with well-structured explanations
