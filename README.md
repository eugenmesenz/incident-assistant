# AI Incident Assistant

A minimal but well-structured CLI application that analyzes incident descriptions using Google Gemini LLM and returns structured JSON responses.

## Features

- **Clear Pipeline Architecture**: Input parsing → context loading → prompt construction → LLM call → output validation → retry logic
- **Structured Output**: Returns JSON with category, severity, summary, and hypotheses
- **Intelligent Retries**: Validates responses and retries with stricter prompts (up to 2 retries)
- **System Context**: Hardcoded knowledge about microservices architecture and past incidents
- **Deterministic Analysis**: Uses low temperature (0.2) for consistent results
- **Comprehensive Validation**: Type checking, required fields, and value constraints
- **Logging**: Built-in logging for debugging and monitoring

## Project Structure

```
incident-assistant/
├── main.py              # CLI entry point with argument parsing
├── orchestrator.py      # Pipeline orchestration and incident analysis
├── llm_client.py        # OpenAI API wrapper with configuration
├── validator.py         # JSON validation with detailed error messages
├── prompts.py           # System and user prompt templates
├── context.py           # System architecture and incident knowledge base
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Installation

1. **Clone or create the project directory**
   ```bash
   mkdir incident-assistant
   cd incident-assistant
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Google API key** (choose one method):

   **Option A: File-based (recommended)**
   - Get key at [Google AI Studio](https://aistudio.google.com/apikey)
   - Create `.google_api_key` file in project directory:
   ```bash
   echo "your-api-key-here" > .google_api_key
   ```

   **Option B: .env file**
   ```bash
   echo "GOOGLE_API_KEY=your-api-key-here" > .env
   ```

   **Option C: Environment variable**
   ```bash
   export GOOGLE_API_KEY="your-api-key-here"
   ```

## Usage

### Command-line argument:
```bash
python main.py "Users cannot complete payments, many timeouts observed"
```

### Standard input:
```bash
echo "Payment service is returning 500 errors" | python main.py
```

### With verbose output:
```bash
python main.py --verbose "Database is slow"
```

### Custom model and retries:
```bash
# Using faster flash model (default)
python main.py "Auth service failing"

# Using more powerful pro model
python main.py --model "gemini-2.5-pro" --retries 3 "Complex incident analysis"

# Using newest flash model
python main.py --model "gemini-3.0-flash" "Database issue"
```

**Available Models:**
- `gemini-2.5-flash` (fast, free tier) - **default**
- `gemini-2.5-pro` (more powerful)
- `gemini-3.0-flash` (newest, experimental)

## Command-line Options

- `incident`: Incident description (optional if reading from stdin)
- `--model`: Gemini model to use (default: gemini-pro)
- `--retries`: Maximum retry attempts (default: 2)
- `--verbose`: Enable verbose logging

## Output Format

The tool returns JSON with this structure:

```json
{
  "category": "payment",
  "summary": "Users are experiencing timeouts when attempting to complete payment transactions.",
  "severity": "high",
  "hypotheses": [
    {
      "title": "External Payment Provider Outage",
      "reasoning": "Payment-service depends on external providers. Timeouts suggest provider is slow or unavailable.",
      "next_steps": [
        "Check payment provider status page",
        "Review payment-service logs for timeout errors",
        "Check network connectivity to provider"
      ]
    }
  ]
}
```

## System Context

The analyzer understands the following system architecture:

**Components:**
- api-gateway: Routes HTTP requests
- auth-service: Authentication
- payment-service: Payments (depends on external providers)
- billing-service: Billing and balances
- notification-service: Email/SMS (depends on SMTP/SMS)
- reporting-service: Heavy DB queries

**Key Notes:**
- Centralized logging via ELK stack
- PostgreSQL database backend
- Payment-service depends on external providers
- Notification-service depends on SMTP and SMS gateways
- Reporting-service can overload the database

**Past Incidents:**
- Payment timeouts due to external provider issues
- Slow payments caused by DB load from reporting
- Missing emails due to SMTP issues
- Auth failures due to invalid tokens

## Example Scenarios

### Scenario 1: Payment Timeout
```bash
python main.py "Users report that payment transactions are timing out. The error happens consistently when trying to process payments."
```

Expected output: Analysis pointing to external payment provider or database load issues.

### Scenario 2: Auth Service Failure
```bash
python main.py "Users unable to log in. Auth service returning invalid token errors."
```

Expected output: Analysis focusing on token validation and auth-service logic.

### Scenario 3: Performance Degradation
```bash
python main.py "Reports are taking very long to generate, and users report slow page loads across the system."
```

Expected output: Analysis pointing to reporting-service overloading the database.

## Architecture Details

### Pipeline Flow

1. **Input Parsing** (main.py)
   - Accept incident description via CLI argument or stdin
   - Validate input is non-empty

2. **Context Loading** (orchestrator.py)
   - Load system architecture information
   - Prepare system prompt with context

3. **Prompt Construction** (prompts.py)
   - Build user prompt from incident description
   - Use stricter prompts on retries

4. **LLM Call** (llm_client.py)
   - Call OpenAI API with low temperature (0.2)
   - Handle API errors gracefully

5. **Output Validation** (validator.py)
   - Parse JSON response
   - Validate structure and types
   - Check required fields and constraints

6. **Retry Logic** (orchestrator.py)
   - On validation failure, retry with stricter prompt
   - Up to 2 retries (configurable)
   - Return final result or error

### Key Design Principles

- **Separation of Concerns**: Each module has a single responsibility
- **Clear Boundaries**: Functions are small and focused
- **Error Handling**: Comprehensive validation and retry logic
- **Logging**: Built-in debugging support
- **No Frameworks**: Standard library + minimal dependencies
- **Configuration**: API key from environment variable only

## Troubleshooting

### "Google API key not found"
Ensure API key is provided via one of these methods:
  - Create `.google_api_key` file with your key
  - Create `.env` file with: `GOOGLE_API_KEY=your-key`
  - Set `GOOGLE_API_KEY` environment variable
  - Get a free key at [Google AI Studio](https://aistudio.google.com/apikey)

### "google-generativeai package not found"
- Install dependencies: `pip install -r requirements.txt`

### "Invalid JSON" or "Missing required fields"
- The LLM response didn't match the expected format
- With `--verbose` flag, you'll see the actual response
- Try again - sometimes LLMs have inconsistent output
- Use `--retries 3` to allow more retry attempts

### Rate limiting errors
- Wait before making another request
- Gemini API has usage limits on free tier

## Testing

Test examples are included as comments in the code. To test manually:

```bash
# Test 1: Payment issue
python main.py "Payment transactions are failing with timeouts"

# Test 2: Multi-service issue
python main.py "Users report slow login, then timeouts on payments, and missing notifications"

# Test 3: Performance issue
python main.py "System became very slow after we enabled detailed reporting. Database seems overloaded."
```

## Configuration

### API Key Priority

The application loads the API key in this order:

1. **`.google_api_key` file** (recommended for local development)
   ```bash
   echo "your-api-key" > .google_api_key
   ```

2. **`.env` file** (for multiple variables)
   ```bash
   cp .env.example .env
   # Edit .env and add your key
   cat .env
   # GOOGLE_API_KEY=your-api-key
   ```

3. **Environment variable** (for CI/CD or system-wide)
   ```bash
   export GOOGLE_API_KEY="your-api-key"
   ```

**Security Note:** Both `.google_api_key` and `.env` are in `.gitignore` and won't be committed to version control.

### Other Settings

The analyzer uses:
- **Temperature**: 0.2 (low for deterministic output)
- **Max Tokens**: 2000 per response
- **Model**: Configurable via CLI, defaults to gemini-2.5-flash
- **Retries**: Configurable via CLI, defaults to 2

All are settable via CLI options or can be modified in the code.

## Future Enhancements

Potential improvements (not implemented to keep it minimal):
- Multi-provider support (OpenAI, Claude, Llama, etc.)
- Persist analysis history to database
- Web API interface
- Integration with incident tracking systems (Jira, PagerDuty)
- Custom system context loading from files
- Rate limiting and caching

## License

MIT License
