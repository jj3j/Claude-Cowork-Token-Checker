# Claude Cowork Token Usage Extractor

A small Python script that reads a Claude Cowork `audit.jsonl` file and extracts the token usage for a specific chat session.

It totals these four parameters:

* `input_tokens`
* `output_tokens`
* `cache_creation_input_tokens`
* `cache_read_input_tokens`

This avoids manually opening and searching through a large `audit.jsonl` file.

## Requirements

* Python 3
* A Claude Cowork session `audit.jsonl` file
* No external Python packages are required

## Finding the Audit File

On macOS, Claude Cowork session files are generally stored under:

```text
~/Library/Application Support/Claude/local-agent-mode-sessions/
```

Each Cowork session normally has its own directory containing:

```text
audit.jsonl
```

To list all Cowork audit files:

```bash
find "$HOME/Library/Application Support/Claude/local-agent-mode-sessions" \
  -type f \
  -name "audit.jsonl"
```

To find the most recently modified audit file:

```bash
find "$HOME/Library/Application Support/Claude/local-agent-mode-sessions" \
  -type f \
  -name "audit.jsonl" \
  -print0 | xargs -0 ls -t | head -1
```

Match the file modification time with the time the Cowork conversation was started.

## Usage

Run the script and provide the path to the session’s `audit.jsonl` file:

```bash
python3 cowork-tokens.py "/full/path/to/audit.jsonl"
```

Example:

```bash
python3 cowork-tokens.py \
  "$HOME/Library/Application Support/Claude/local-agent-mode-sessions/example/local_session-id/audit.jsonl"
```

You can also drag the `audit.jsonl` file from Finder into Terminal after typing:

```bash
python3 cowork-tokens.py 
```

Dragging the file into Terminal automatically inserts its full path.

## Example Output

```text
Claude Cowork token totals
----------------------------------------------------
input_tokens                   12,345
output_tokens                   4,321
cache_creation_input_tokens    25,000
cache_read_input_tokens       150,000
----------------------------------------------------
Usage records found:               42
```

## How It Works

The script:

1. Reads the audit file one JSON line at a time.
2. Recursively scans nested objects and arrays.
3. Finds numeric values matching the four supported token fields.
4. Adds the values together.
5. Reports invalid JSON lines without stopping the entire scan.

Because the file is processed line by line, the script can handle large audit logs without loading the entire file into memory.

## Token Cost Calculation

The script only extracts token totals. It does not calculate cost because pricing depends on the Claude model and the applicable cache pricing.

The general API-equivalent cost formula is:

```text
cost =
  input_tokens × input_rate
  + output_tokens × output_rate
  + cache_creation_input_tokens × cache_write_rate
  + cache_read_input_tokens × cache_read_rate
```

Token prices are normally stated per one million tokens:

```text
cost_usd =
  (input_tokens / 1,000,000 × input_rate)
  + (output_tokens / 1,000,000 × output_rate)
  + (cache_creation_input_tokens / 1,000,000 × cache_write_rate)
  + (cache_read_input_tokens / 1,000,000 × cache_read_rate)
```

Use the current Anthropic API pricing for the model used by the Cowork session.

## Important Notes

* This produces an API-equivalent token usage estimate.
* It does not represent an itemized charge against a Claude subscription.
* A Cowork chat may perform multiple internal model calls for one visible request.
* The resulting totals may therefore be much larger than the visible prompt and response.
* Cache creation and cache reads must be counted separately because they use different prices.
* The local Claude Desktop storage structure may change between versions.
* Some audit files may not expose token usage fields. In that case, the script reports that no matching fields were found.

## Error: `SyntaxError` When Installing the Script

Commands such as:

```bash
cat > ~/cowork-tokens.py <<'PY'
```

must be executed in Terminal using `zsh` or another shell.

Do not paste shell commands into the Python prompt:

```text
>>>
```

To exit the Python prompt:

```python
exit()
```

Then run the command from the normal Terminal prompt:

```text
%
```

or:

```text
$
```

## Privacy

Cowork audit files may contain prompts, responses, file paths, tool activity, and other session information.

Do not upload an actual `audit.jsonl` file to GitHub.

A suitable `.gitignore` entry is:

```gitignore
audit.jsonl
*.jsonl
local-agent-mode-sessions/
```

Before publishing logs or sample output, verify that they do not contain sensitive information.

## Disclaimer

This project is an independent utility and is not affiliated with, endorsed by, or maintained by Anthropic.
