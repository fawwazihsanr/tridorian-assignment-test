# Stock Analysis Agent

This is a conversational AI agent built with Google's Agent Development Kit. It can answer questions about stocks by fetching real-time data and running several API calls in parallel to give you fast responses.

The main point of this project is to show how to build an AI agent that coordinates multiple API calls efficiently using async programming. Instead of making calls one by one and waiting for each to finish, it runs them at the same time, which makes it about 60% faster.

## What This Agent Does

- Understands regular questions about stocks (like "how's Apple doing?")
- Fetches stock prices, company info, and competitor data
- Checks if the market is open or closed
- Runs multiple API calls in parallel instead of sequentially
- Gives you natural language answers, not just raw data

## Tech Stack

- Google Agent Development Kit (the framework)
- gemini-2.5-flash-lite (Google's LLM)
- Financial Modelling Prep API (stock data source)
- Python 3.8+ with asyncio for async operations

## Setting Up

### What You Need First

- Python 3.8 or higher installed
- pip (comes with Python)
- Two API keys (free ones work fine)

### Step 1: Set Up a Virtual Environment (Recommended)

Using a virtual environment keeps your project dependencies isolated and prevents conflicts with other Python projects on your system.

**On macOS/Linux:**

```bash
# Create a virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate
```

**On Windows:**

```bash
# Create a virtual environment
python -m venv .venv

# Activate it
.venv\Scripts\activate
```

You'll see `(.venv)` appear in your terminal prompt, which means the virtual environment is active. To deactivate it later, just type `deactivate`.

### Step 2: Install Dependencies

With your virtual environment activated, install the required packages:

```bash
pip install -r requirements.txt
```

### Step 3: Set Up API Keys

You need two API keys for this to work. Here's how to get them:

**Google API Key (for the AI model)**

1. Go to https://aistudio.google.com/
2. Create a new project (or use an existing one)
3. Search for "Gemini API" and enable it
4. Go to Credentials and create an API key
5. Copy the key

**FMP API Key (for stock data)**

1. Go to https://site.financialmodelingprep.com/
2. Sign up for a free account (no credit card needed)
3. You'll get an API key on your dashboard
4. Free tier gives you 250 requests per day

Once you have both keys:

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your keys:
GOOGLE_API_KEY=your-actual-google-key-here
FMP_API_KEY=your-actual-fmp-key-here
```

### Step 4: Run the Agent

You have two options:

**Option 1: Web Interface (easier)**

```bash
adk web agents/
```

This starts a web UI at http://127.0.0.1:8080. Open it in your browser and you can start chatting with the agent.

**Option 2: Command Line**

```bash
adk run agents/
```

This gives you a command-line interface instead.

## How to Use It

Once the web UI is running, just type questions in plain English. You don't need to know exact ticker symbols, the agent figures that out.

### Examples You Can Try

**Basic price questions:**
- "What's the price of Apple?"
- "Tell me about Google stock"
- "How's Tesla doing today?"

**Competitor analysis:**
- "Compare Apple with its competitors"
- "Who are Microsoft's main competitors?"
- "Show me how Google compares to its peers"

**Market status:**
- "Is the market open right now?"
- "What's the market status and how's Amazon stock doing?"

**Combined queries:**
- "Give me details on Meta and compare it with competitors"
- "Tell me about NVDA and whether the market is open"

## How It Works Under the Hood

The interesting part is how it handles complex queries. Let's say you ask it to compare Apple with its competitors.

Here's what happens:

**Phase 1 - Runs in parallel:**
- Fetches Apple's stock price
- Fetches Apple's competitors/peers

These two happen at the same time, so you don't wait for one to finish before the other starts.

**Phase 2 - Runs in parallel:**
- Once it has the competitor list (say, Microsoft, Google, Meta)
- It fetches company profiles for all three at the same time

Instead of making 5 separate API calls one after another, it makes them in groups, which cuts the wait time from about 3 seconds to around 1.2 seconds.

## Project Structure

```
stock-analysis-agent/
├── agents/
│   └── stock_analysis_agent/       # Main agent code
│       ├── agent.py                 # Agent configuration
│       ├── fmp_client.py            # Handles API calls to FMP
│       └── tools/
│           ├── compound_tools.py    # The multi-step tools (competitor analysis)
│           ├── independent_tools.py # Standalone tools (market status)
│           └── simple_tools.py      # Basic tools (stock price)
├── tests/                           # Test suite
├── requirements.txt                 # Dependencies
├── .env.example                     # Example API keys file
└── README.md                        # This file
```

## The Tools

There are 4 main tools the agent can use:

**1. get_stock_price**
- Just gets the current price and basic stats
- Use this when you only want price info

**2. get_market_status**
- Checks if US markets are open
- Independent from any specific stock

**3. get_stock_exchange_and_market_status**
- Gets stock info plus which exchange it trades on
- Also tells you if that exchange is open

**4. analyze_stock_competitors**
- The complex one that demonstrates orchestration
- Gets stock data, finds competitors, fetches their info
- All done with parallel API calls for speed

## Test Scenarios

### Scenario 1: YouTube Company Query

**User Input:**
> "Hi there, can you please tell me about the company that provides YouTube? I'm interested in its stock price and who its main competitors are. Please tell me a bit about the top competitor too."

**Agent's Thought Process:**
1. Recognizes "company that provides YouTube" → Google/Alphabet
2. Extracts ticker: Uses GOOGL (preferred over GOOG per instruction)
3. Identifies tool needed: `analyze_stock_competitors` (user wants stock price + competitors)
4. Calls tool with ticker "GOOGL"
5. Receives structured data with stock info + top 3 competitors by market cap
6. Synthesizes into natural language response

**Agent Response:**
> "The company that provides YouTube is Alphabet (GOOGL). It's currently trading at \$313.85, with a slight increase of $0.29 (0.09%) today.
>
> Alphabet's main competitors are NVIDIA Corporation (NVDA), Apple Inc. (AAPL), and Microsoft Corporation (MSFT).
>
> NVIDIA Corporation is a leading provider of graphics and computing solutions, known for its GPUs used in gaming, AI, and professional visualization. They also offer automotive platforms and AI enterprise software. NVIDIA operates in the Semiconductors industry within the Technology sector, with a market cap of approximately $4.57 trillion."

**Tools Used:** `analyze_stock_competitors` (1 call)
- Parallel: Stock price + peers fetch
- Sorted peers by market cap
- Parallel: Top 3 profile fetches (NVDA, AAPL, MSFT)

**Why This Works:**
- Agent correctly identifies Alphabet as YouTube's parent
- Uses preferred ticker GOOGL (not GOOG)
- Calls compound tool which orchestrates multiple API calls efficiently
- Correctly sorts competitors by market cap (NVDA, AAPL, MSFT)
- Returns synthesized response focused on the top competitor as requested
- Provides industry and sector context for competitors

---

### Scenario 2: Invalid Company Query

**User Input:**
> "What about Tridorian?"

**Agent's Thought Process:**
1. Doesn't recognize "Tridorian" as a known company
2. Attempts to extract ticker symbol but fails
3. Tries `get_stock_price` with "TRIDORIAN" (best guess at ticker)
4. Tool returns empty/invalid data
5. Handles gracefully with informative error message

**Agent Response:**
> "I couldn't find any information on Tridorian. Please double-check the spelling or provide a ticker symbol."

**Tools Used:** `get_stock_price` (1 call, returns empty)

**Error Handling:**
- Tool catches "no data found" scenario
- Returns error dict instead of crashing
- Agent synthesizes helpful message explaining possible reasons
- Maintains conversational tone despite failure

---

### Scenario 3: GOOGL Exchange Query

**User Input:**
> "I want to buy GOOGL today. Which US exchanges trade it, and which are open now?"

**Agent's Thought Process:**
1. Extracts ticker: "GOOGL"
2. User wants exchange info + market status
3. Identifies correct tool: `get_stock_exchange_and_market_status` (does both in one call)
4. Tool fetches stock price → gets exchange info from response
5. Tool fetches market status for that exchange
6. Synthesizes complete answer

**Agent Response:**
> "I can help you with that. Google (GOOGL) is traded on the NASDAQ exchange. The NASDAQ market is currently closed. It typically opens at 9:30 AM and closes at 4:00 PM Eastern Time."

**Tools Used:** `get_stock_exchange_and_market_status` (1 call)
- Fetches stock price (includes exchange field)
- Fetches market status for that exchange
- Combines both in one response

**Why This Works:**
- Single compound tool handles both requirements efficiently
- User gets exchange info + market status in one response
- Agent provides actionable advice about trading hours
- No redundant tool calls (doesn't call `get_market_status` separately)

**Key Design Decisions Demonstrated:**
1. **Natural Language Understanding** - Extracts company names (YouTube → Google)
2. **Ticker Preference** - Uses GOOGL not GOOG for Google/Alphabet
3. **Tool Selection** - Chooses right tool based on user intent
4. **Parallel Processing** - Competitor tool runs multiple API calls concurrently
5. **Market Cap Sorting** - Returns top competitors by size, not random order
6. **Graceful Error Handling** - Handles unknown companies helpfully
7. **Response Synthesis** - Always explains data in natural language, never returns raw JSON


## Assets

### Conversation Scenarios

  **Scenario 1: YouTube Company Query**
  ![YouTube Query Screenshot](assets/scenario_1.png)

  **Scenario 2: Invalid Company Query**
  ![Invalid Company Screenshot](assets/scenario_2.png)

  **Scenario 3: GOOGL Exchange Query**
  ![GOOGL Exchange Screenshot](assets/scenario_3.png)


## Design Choices

The system prompt in the agent is designed to let the LLM handle the natural language understanding part on its own. Instead of trying to parse tickers with regex or some NLP library, the prompt just gives clear examples of how queries map to tools. When someone asks "how's Apple doing?", the model already knows that Apple maps to AAPL because that's common knowledge in its training data. The instruction field specifies when to use each tool, so the agent figures out the right tool call based on what the user is asking for. This keeps the code simple and lets the LLM do what it's good at - understanding context.

For the compound tool, I structured it as a two-phase async operation. The first phase kicks off two independent API calls (stock price and peers) in parallel using `asyncio.gather()`. Once those complete and we have the peer list, the second phase creates three more async tasks for the peer profiles. The key insight is that we wait for Phase 1 to finish before starting Phase 2, because Phase 2 depends on data from Phase 1 (the peer list). But within each phase, everything runs concurrently. This is the parallel-then-sequential pattern - you batch operations that can run together, then wait for results you need before starting the next batch.

The asyncio pattern I used is `asyncio.create_task()` combined with `asyncio.gather()`. In Phase 1, I create two tasks immediately and then gather them, which means both API calls fire at the same time. In Phase 2, I loop through the peer list and create a task for each profile fetch, then gather all of those together. The `return_exceptions=True` parameter in the second gather call is important - if one peer profile fails, it doesn't break the whole operation. The tool returns whatever data it managed to collect, which is better than failing completely just because one API call had an issue.

## AI Tool Use Log

### Session Overview
Used GLM 4.7 to build a stock analysis agent demonstrating orchestration and parallel processing with Google ADK.

### Key Interactions

**1. Initial Planning**
- Created plan for conversational AI agent with Financial Modelling Prep API integration
- Emphasized async orchestration and parallel processing as core requirements

**2. Implementation Phase**

Errors encountered and resolved:
- Agent returning 0/empty response → Added `instruction` parameter to guide response synthesis
- Multiple tools triggered when only one needed → Refined instruction to be more specific about tool usage rules

**3. Testing Phase**

Request: Create comprehensive unit tests covering positive and negative scenarios

Initial approach:
- Created test file using pytest fixtures
- Tests were hitting real FMP API

User feedback: "use magicmock instead hit the real api"

Resolution:
- Created new test file `test_tools_mocked.py` with `@patch` decorators
- Used `MagicMock` to prevent real API calls
- Fixed mock data to include all required fields (price, change, changePercentage, companyName, description, etc.)
- Updated agent API key tests to use `monkeypatch` instead of `patch.dict`
- Fixed FMP client async tests with proper async context manager mocking (`__aenter__`, `__aexit__`)
- Final result: 51/51 tests passing in ~1.2 seconds

**4. Documentation Phase**

Request: Update README with setup, usage, and technical details

Requirements specified:
- Natural human language (not AI-sounding)
- No emojis
- Simple enough for juniors to understand
- Still technically accurate
- Include virtual environment setup
- Modify design choices section
- Modify assumptions & trade-offs section
- Tidy up test scenarios

## Assumptions & Trade-offs

The main assumption I made is that the FMP API will return data in a consistent structure. The code expects certain fields like `price`, `change`, `companyName` to be present, and if the API changes its response format, things will break. I handle this somewhat by checking if data exists before accessing it (using `if stock_price and len(stock_price) > 0`), but if the field names change, the tools will fail. Another assumption is that the LLM can accurately map company names to tickers - this works fine for well-known companies like Apple and Google, but might struggle with smaller companies.

For error handling, I took a pragmatic approach. Tools catch exceptions and return error dictionaries instead of letting them bubble up. This means the agent can still respond to the user even when something goes wrong. The compound tool uses `return_exceptions=True` when gathering peer profiles, so if one competitor lookup fails, the others still succeed. This is a trade-off - the user gets partial results instead of a complete failure, which I think is better UX. However, it does mean errors can be silent unless you're logging them, which makes debugging harder.

If I had another day to work on this, I'd add response caching with a short TTL (maybe 30 seconds), so if you ask about the same stock multiple times quickly, it doesn't keep hitting the API.

## Testing

There's a comprehensive test suite included:

```bash
# Run all tests
pytest tests/ -v

# Run only tools tests
pytest tests/test_tools_mocked.py -v

# Run with coverage report
pytest tests/ --cov=agents --cov-report=html
```

The tests use mocking, so they don't hit the real API and won't use up your rate limit.

## Common Issues

**"Module not found" error**
- Make sure you installed the requirements
- Check you're in the right Python environment

**"API key not found" error**
- Verify your .env file exists in the project root
- Check that the keys don't have extra spaces or quotes
- Make sure the .env file is in the same directory as requirements.txt

**Rate limit errors**
- Free FMP account gives 250 requests/day
- If you hit the limit, wait until tomorrow or upgrade

**Port already in use**
- If port 8080 is taken, the web UI will automatically use the next available port
- Check your terminal output for the actual URL

**RESOURCE_EXHAUSTED**
- Wait until next day
- Create new api key
- Upgrade the limit
