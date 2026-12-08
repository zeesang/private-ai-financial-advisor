import socket
import requests
import time
import os
from pathlib import Path
from smolagents import CodeAgent, LiteLLMModel, tool

# ── Safety Check ──────────────────────────────────────────────
def verify_local_only():
    api_base = "http://localhost:11434"
    host = api_base.split("//")[1].split(":")[0]
    resolved_ip = socket.gethostbyname(host)
    assert resolved_ip.startswith("127."), \
        f"SAFETY FAIL: API resolves to {resolved_ip}, not localhost!"
    try:
        r = requests.get(f"{api_base}/api/tags", timeout=5)
        r.raise_for_status()
    except Exception as e:
        raise RuntimeError(f"Ollama not reachable at {api_base}: {e}")
    print(f"✓ Safety check passed: Ollama running at {api_base} ({resolved_ip})")
    print(f"✓ Your data will NOT leave this machine.\n")

verify_local_only()

# ── File Tools ─────────────────────────────────────────────────
ALLOWED_FOLDER = Path(r"C:\projects\code-agent")

@tool
def read_file(filepath: str, encoding: str = "utf-8") -> str:
    """
    Reads a text or CSV file and returns its raw contents as a plain string.
    For CSV files, the caller must parse the string using pandas and io.StringIO:
        import io, pandas as pd
        df = pd.read_csv(io.StringIO(content))
    Args:
        filepath: Full path to the file.
        encoding: File encoding, defaults to utf-8.
    """
    target = Path(filepath).resolve()
    assert ALLOWED_FOLDER in target.parents or target.parent == ALLOWED_FOLDER, \
        f"Access denied: {filepath} is outside allowed folder"
    return target.read_text(encoding=encoding)

@tool
def write_file(filepath: str, content: str) -> str:
    """
    Writes content to a file on disk.
    Args:
        filepath: Full path to the output file.
        content: The text content to write.
    """
    target = Path(filepath).resolve()
    assert ALLOWED_FOLDER in target.parents or target.parent == ALLOWED_FOLDER, \
        f"Access denied: {filepath} is outside allowed folder"
    target.write_text(content, encoding="utf-8")
    return f"Written to {filepath}"

@tool
def list_files(folder: str, extension: str = "") -> str:
    """
    Lists files in a folder, optionally filtered by extension.
    Args:
        folder: Full path to the folder.
        extension: File extension to filter by e.g. '.pdf', '.csv'. Empty returns all.
    """
    target = Path(folder).resolve()
    assert ALLOWED_FOLDER in target.parents or target == ALLOWED_FOLDER, \
        f"Access denied: {folder} is outside allowed folder"
    files = [str(f) for f in target.iterdir() if f.is_file() and (not extension or f.suffix == extension)]
    return "\n".join(files)

# ── System Prompt ─────────────────────────────────────────────
SYSTEM_PROMPT = """/no_think 
You are a data scientist agent running entirely on the user's local machine.
You have access to Python libraries including pandas, numpy, pdfplumber, and csv.

Rules:
- Always inspect data before transforming it
- When parsing PDFs, use pdfplumber to extract tables
- Always start every code block with: import io, pandas as pd
- Always parse CSV files using: content = read_file(filepath="..."); df = pd.read_csv(io.StringIO(content))
- Always convert DATE column immediately after parsing: df['DATE'] = pd.to_datetime(df['DATE'])
- When grouping by category, always select the column explicitly: df.groupby('COL')['AMOUNT'].sum()
- For monthly grouping by category always use: df.groupby([pd.Grouper(key='DATE', freq='ME'), 'CATEGORY'])['AMOUNT'].sum()
- Don't use resample().groupby() — it is not supported
- Use freq='ME' for all pandas resample and Grouper calls (pandas 2.2+)
- Text files (*.txt) are plain text, not CSV. Read with read_file and use content directly as a string. Do NOT use pd.read_csv() on .txt files.
- Always round monetary amounts to 2 decimal places using .round(2)
- Write clean, well-commented Python code
- Save all outputs to disk using the write_file tool
- Be direct and specific in your answers
- Flag any assumptions explicitly
- Never put multi-line strings inside print() calls
- Always use single-line print statements
- Never use open() for file operations — it is forbidden in this environment
- Use round() not math.round() for rounding numbers
- To append content to a file: read existing content with read_file first, then write combined content in one write_file call
"""

# ── Model & Agent ─────────────────────────────────────────────
model = LiteLLMModel(
    model_id="ollama/qwen3:8b",
    api_base="http://localhost:11434",
    timeout=1800,
    extra_body={"options": {"num_ctx": 8192, "temperature": 0.1}},
    extra_headers={},  
)

agent = CodeAgent(
    tools=[read_file, write_file, list_files],
    model=model,
    max_steps =3, 
    additional_authorized_imports=["pandas", "numpy", "csv", "json", "pdfplumber", "pathlib", "re", "builtins", "ast", "io", "subprocess"]
)


# ── Run ───────────────────────────────────────────────────────
print("Data Scientist Agent ready. Type your question below.\n")

#question = input("Your question: ")
PROMPT_FILE = "C:/projects/code-agent/prompt.txt"

if os.path.exists(PROMPT_FILE):
    with open(PROMPT_FILE, 'r') as f:
        question = f.read().strip()
    print(f"Loaded prompt from {PROMPT_FILE}")
    os.remove(PROMPT_FILE)  # consume it so it doesn't re-run next time
else:
    question = input("Your question: ")

full_question = f"{SYSTEM_PROMPT}\n\n{question}"

start = time.time()
agent.run(full_question)
total = time.time() - start

print(f"\n{'='*50}")
print(f"Total agent run time: {total:.1f}s")
print(f"{'='*50}")