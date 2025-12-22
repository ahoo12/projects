# Project Improvement Suggestions

---

## 1. Language and Comments

- Replace all Persian (Farsi) comments with clear and professional English comments.
- Use consistent terminology (name of variables) throughout the codebase.
- Add docstrings to all public functions, classes, and modules.

---

## 2. Folder Structure

Refactor the code into a modular structure:

src/
├── strategy.py
├── backtester.py
├── market_data.py
├── portfolio.py
├── visualization.py
└── utils.py

Responsibilities:
- strategy.py: Stoikov quote calculation logic
- backtester.py: Simulation loop and execution logic
- market_data.py: Data loading and preprocessing
- portfolio.py: Inventory, cash, and PnL tracking
- visualization.py: Plotting and analysis tools

---

## 3. Refactor Scripts into Classes

Avoid script-style code with global variables. Encapsulate logic into classes.

Example:

class StoikovStrategy:
    def __init__(self, risk_aversion, volatility, time_horizon):
        ...

    def compute_quotes(self, mid_price, inventory):
        ...

---

## 4. Code Quality and Professional Practices

- Remove hard-coded parameters and magic numbers.
- Pass parameters via constructors or configuration objects.
- Validate inputs such as prices, inventory values, and volatility (add data validation code)
- Use descriptive variable names.

---

## 5. Backtesting Engine

Introduce a dedicated backtesting class:

class Backtester:
    def __init__(self, strategy, market_data):
        ...

    def run(self):
        ...

    def compute_metrics(self):
        ...

Recommended metrics:
- Total profit and loss
- Maximum drawdown
- Inventory distribution
- Number of trades

---

## 6. Data Handling

- Store historical data in a dedicated data directory.
- Keep data loading logic separate from strategy logic.

---

## 7. Visualization Improvements

- Move plotting logic into reusable functions.
- Plot bid and ask prices, inventory trajectory, and cumulative PnL.
- Generate plots from stored simulation results rather than live state.

---

## 8. Testing

- Add unit tests under a tests directory.
- Test spread calculation, reservation price behavior, and inventory updates.
- Use pytest for test execution.

---

## 9. Configuration and Reproducibility

- Centralize parameters in a configuration file or dictionary.
- Fix random seeds where randomness is involved.
- Log simulation parameters together with results.

---

## 10. Documentation and Presentation

- Explain financial intuition where appropriate.
- Ensure the repository runs end-to-end without manual code edits.

