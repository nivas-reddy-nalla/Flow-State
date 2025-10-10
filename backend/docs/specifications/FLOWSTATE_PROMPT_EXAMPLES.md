# FlowState Prompt and Response Examples

## Example 1: Programming Activity

### Input Data:
```
Application Name: Visual Studio Code
Window Title: main.py - flowstate - Visual Studio Code
URL: N/A
Screen Text Content:
import requests
from typing import Dict, Optional
import json

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = "llama2"
    
    def generate(self, prompt: str, timeout: int = 30) -> Dict[str, any]:
        """
        Send prompt to Ollama and get response
        """
        endpoint = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        
Terminal Output:
Running tests...
test_ollama_connection.py::test_connection PASSED
test_ollama_connection.py::test_generate FAILED
```

### Expected LLM Response:
```json
{
    "activity_description": "The user is developing a Python client for Ollama API integration in Visual Studio Code. They are working on a class called OllamaClient that handles API requests and are currently running unit tests, with one test passing and another failing.",
    
    "category": "achieving",
    
    "subcategory": "programming",
    
    "key_topics": ["Python", "Ollama API", "REST client", "unit testing", "API integration"],
    
    "summary": "Developing and testing an Ollama API client implementation with mixed test results.",
    
    "context_clues": ["Working on flowstate project", "test_generate is failing", "Using requests library for HTTP calls"],
    
    "confidence_score": 0.95
}
```

---

## Example 2: Research/Learning Activity

### Input Data:
```
Application Name: Google Chrome
Window Title: Understanding Machine Learning Algorithms - Medium
URL: https://medium.com/article/understanding-ml-algorithms
Screen Text Content:
Understanding Machine Learning Algorithms
A comprehensive guide to supervised and unsupervised learning

By Sarah Johnson · 15 min read

Table of Contents:
1. Introduction to Machine Learning
2. Supervised Learning
   - Linear Regression
   - Decision Trees
   - Neural Networks
3. Unsupervised Learning
   - K-Means Clustering
   - Principal Component Analysis

Supervised learning is a type of machine learning where the model is trained on labeled data...

Comments (45)
Bookmark
Share
```

### Expected LLM Response:
```json
{
    "activity_description": "The user is reading an educational article on Medium about machine learning algorithms. The article covers both supervised and unsupervised learning methods and appears to be a comprehensive 15-minute guide written by Sarah Johnson.",
    
    "category": "learning",
    
    "subcategory": "research",
    
    "key_topics": ["Machine Learning", "Supervised Learning", "Unsupervised Learning", "Neural Networks", "Data Science"],
    
    "summary": "Reading a comprehensive guide to understand different types of machine learning algorithms.",
    
    "context_clues": ["15 min read article", "45 comments indicating popular content", "Structured with table of contents"],
    
    "confidence_score": 0.98
}
```

---

## Example 3: Problem Solving Activity

### Input Data:
```
Application Name: Terminal
Window Title: zsh - ~/projects/flowstate
URL: N/A
Screen Text Content:
$ pip install pytesseract
Collecting pytesseract
  Using cached pytesseract-0.3.10-py3-none-any.whl
Installing collected packages: pytesseract
ERROR: Could not install packages due to an OSError: [Errno 13] Permission denied: '/usr/local/lib/python3.9/site-packages/pytesseract'
Consider using the `--user` option or check the permissions.

$ sudo pip install pytesseract
Password:
Sorry, try again.
Password:

$ pip install --user pytesseract
Collecting pytesseract
  Using cached pytesseract-0.3.10-py3-none-any.whl
Installing collected packages: pytesseract
Successfully installed pytesseract-0.3.10
```

### Expected LLM Response:
```json
{
    "activity_description": "The user is troubleshooting a Python package installation issue in the terminal. They encountered a permission error when trying to install pytesseract, attempted to use sudo (with incorrect password), and finally succeeded by using the --user flag.",
    
    "category": "solving",
    
    "subcategory": "debugging",
    
    "key_topics": ["pip", "pytesseract", "Python packages", "permission errors", "terminal commands"],
    
    "summary": "Resolving permission issues while installing the pytesseract Python package.",
    
    "context_clues": ["Working in flowstate project directory", "Permission denied error", "Successfully resolved with --user flag"],
    
    "confidence_score": 0.92
}
```

---

## Example 4: Communication Activity

### Input Data:
```
Application Name: Slack
Window Title: Slack | engineering-team | Acme Corp
URL: N/A
Screen Text Content:
engineering-team

Sarah Chen  10:45 AM
Hey team, I've pushed the updates to the authentication module. Can someone review PR #234?

Mike Thompson  10:47 AM
I'll take a look! 

You  10:48 AM
Thanks for the update Sarah. I noticed we might need to add rate limiting to the login endpoint. Thoughts?

Sarah Chen  10:49 AM
Good point! I'll add that to the next sprint. Should we use Redis for the rate limiter?

Direct Messages
- John Doe (2)
- Lisa Park
- Team Bot

Channels
# general (5)
# engineering-team
# random
```

### Expected LLM Response:
```json
{
    "activity_description": "The user is participating in a team discussion on Slack about code review and authentication improvements. They suggested adding rate limiting to a login endpoint in response to a colleague's pull request announcement.",
    
    "category": "achieving",
    
    "subcategory": "communication",
    
    "key_topics": ["Code review", "Authentication", "Rate limiting", "Team collaboration", "Pull request"],
    
    "summary": "Collaborating with engineering team on authentication module improvements and security considerations.",
    
    "context_clues": ["PR #234 under review", "Discussing Redis for rate limiting", "Active team conversation", "Acme Corp workspace"],
    
    "confidence_score": 0.94
}
```

---

## Example 5: Low Confidence Scenario

### Input Data:
```
Application Name: Preview
Window Title: Screenshot_2024.png
URL: N/A
Screen Text Content:
[Mostly illegible text with some fragments]
...meeting at 2pm...
...budget report...
[Several overlapping windows making text unclear]
...Q3 results...
```

### Expected LLM Response:
```json
{
    "activity_description": "The user appears to be viewing a screenshot that contains information about a meeting and possibly financial data. The text is largely illegible due to overlapping windows or poor image quality.",
    
    "category": "viewing",
    
    "subcategory": "general",
    
    "key_topics": ["meeting", "budget", "Q3 results"],
    
    "summary": "Viewing a screenshot with partially visible content related to meetings and financial information.",
    
    "context_clues": ["Screenshot file being viewed", "Multiple overlapping elements", "Poor text clarity"],
    
    "confidence_score": 0.35
}
```

---

## Key Patterns for LLM Analysis

### Category Guidelines:
- **learning**: Reading documentation, tutorials, courses, research papers
- **viewing**: Browsing content, checking emails, reviewing documents passively
- **achieving**: Writing code, creating documents, sending messages, completing tasks
- **solving**: Debugging, troubleshooting, fixing errors, answering questions

### Confidence Score Guidelines:
- **0.9-1.0**: Clear text, obvious activity, all context available
- **0.7-0.89**: Most text clear, activity is apparent with minor ambiguity
- **0.5-0.69**: Some text unclear, activity can be inferred
- **0.3-0.49**: Significant text issues, activity is uncertain
- **0.0-0.29**: Text mostly illegible, cannot determine activity

### Context Clues Should Include:
- Specific error messages or status indicators
- Project or file names
- Timestamps or progress indicators
- UI elements that provide additional context
- Any patterns that help understand user intent 