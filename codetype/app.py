"""
CodeType - Speed typing game with real code snippets.
Type code from famous repos as fast as you can.
Tracks WPM, accuracy, and streaks.

Inspired by sdan's viral mini-apps and Brainrot Stimulation.
"""
import json
import random
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, render_template, jsonify, request

BASE_DIR = Path(__file__).parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)

# Code snippets from famous repos/algorithms
SNIPPETS = [
    {"lang": "python", "source": "PyTorch - Softmax", "code": "def softmax(x):\n    e_x = torch.exp(x - torch.max(x))\n    return e_x / e_x.sum(dim=-1, keepdim=True)"},
    {"lang": "python", "source": "NumPy - Dot Product", "code": "def dot(a, b):\n    return sum(x * y for x, y in zip(a, b))"},
    {"lang": "python", "source": "Flask - Hello World", "code": "from flask import Flask\n\napp = Flask(__name__)\n\n@app.route('/')\ndef hello():\n    return 'Hello, World!'"},
    {"lang": "python", "source": "Binary Search", "code": "def binary_search(arr, target):\n    lo, hi = 0, len(arr) - 1\n    while lo <= hi:\n        mid = (lo + hi) // 2\n        if arr[mid] == target:\n            return mid\n        elif arr[mid] < target:\n            lo = mid + 1\n        else:\n            hi = mid - 1\n    return -1"},
    {"lang": "python", "source": "Fibonacci - Memoized", "code": "def fib(n, memo={}):\n    if n in memo:\n        return memo[n]\n    if n <= 1:\n        return n\n    memo[n] = fib(n-1) + fib(n-2)\n    return memo[n]"},
    {"lang": "javascript", "source": "React - useState", "code": "const [count, setCount] = useState(0);\n\nreturn (\n  <button onClick={() => setCount(count + 1)}>\n    Clicked {count} times\n  </button>\n);"},
    {"lang": "python", "source": "List Comprehension", "code": "squares = [x ** 2 for x in range(10) if x % 2 == 0]"},
    {"lang": "python", "source": "Merge Sort", "code": "def merge_sort(arr):\n    if len(arr) <= 1:\n        return arr\n    mid = len(arr) // 2\n    left = merge_sort(arr[:mid])\n    right = merge_sort(arr[mid:])\n    return merge(left, right)"},
    {"lang": "python", "source": "FastAPI Endpoint", "code": "from fastapi import FastAPI\n\napp = FastAPI()\n\n@app.get('/items/{item_id}')\nasync def read_item(item_id: int):\n    return {'item_id': item_id}"},
    {"lang": "python", "source": "Decorator Pattern", "code": "def timer(func):\n    def wrapper(*args, **kwargs):\n        start = time.time()\n        result = func(*args, **kwargs)\n        print(f'{func.__name__}: {time.time()-start:.2f}s')\n        return result\n    return wrapper"},
    {"lang": "javascript", "source": "Fetch API", "code": "const response = await fetch('/api/data');\nconst data = await response.json();\nconsole.log(data);"},
    {"lang": "python", "source": "Context Manager", "code": "class Timer:\n    def __enter__(self):\n        self.start = time.time()\n        return self\n    def __exit__(self, *args):\n        self.elapsed = time.time() - self.start"},
    {"lang": "python", "source": "Attention Mechanism", "code": "scores = torch.matmul(Q, K.transpose(-2, -1))\nscores = scores / math.sqrt(d_k)\nweights = F.softmax(scores, dim=-1)\noutput = torch.matmul(weights, V)"},
    {"lang": "python", "source": "Generator Function", "code": "def fibonacci():\n    a, b = 0, 1\n    while True:\n        yield a\n        a, b = b, a + b"},
    {"lang": "sql", "source": "Window Function", "code": "SELECT name, salary,\n  RANK() OVER (PARTITION BY dept ORDER BY salary DESC) as rank\nFROM employees\nWHERE salary > 50000;"},
    {"lang": "python", "source": "Quick Sort", "code": "def quicksort(arr):\n    if len(arr) <= 1:\n        return arr\n    pivot = arr[len(arr) // 2]\n    left = [x for x in arr if x < pivot]\n    mid = [x for x in arr if x == pivot]\n    right = [x for x in arr if x > pivot]\n    return quicksort(left) + mid + quicksort(right)"},
    {"lang": "python", "source": "Dataclass", "code": "from dataclasses import dataclass\n\n@dataclass\nclass Point:\n    x: float\n    y: float\n\n    def distance(self, other):\n        return ((self.x - other.x)**2 + (self.y - other.y)**2) ** 0.5"},
    {"lang": "javascript", "source": "Promise Chain", "code": "fetch('/api/user')\n  .then(res => res.json())\n  .then(user => fetch(`/api/posts/${user.id}`))\n  .then(res => res.json())\n  .then(posts => console.log(posts))\n  .catch(err => console.error(err));"},
]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/snippet")
def api_snippet():
    snippet = random.choice(SNIPPETS)
    return jsonify(snippet)


@app.route("/api/snippet/<lang>")
def api_snippet_lang(lang):
    filtered = [s for s in SNIPPETS if s["lang"] == lang]
    if not filtered:
        filtered = SNIPPETS
    return jsonify(random.choice(filtered))


if __name__ == "__main__":
    print("\n  CodeType - Speed Typing for Coders")
    print("  http://localhost:5061\n")
    app.run(host="0.0.0.0", port=5061, debug=True)
