# Stoikov Market Making Strategy Implementation

This repository contains a Python implementation of the Stoikov (Avellaneda–Stoikov) market making algorithm. The project is designed as a quantitative finance and data engineering portfolio project, suitable for inclusion in a junior data engineer or quantitative developer CV.

The goal is to compute optimal bid and ask quotes based on market conditions and inventory risk, and to simulate the strategy on historical market data.

---

## Overview

The Stoikov market making model determines optimal bid and ask prices by balancing:
- profit from spread capture,
- inventory risk,
- market volatility,
- risk aversion.

The strategy dynamically adjusts quotes around a reservation price that depends on the market mid-price and the current inventory level.

---

## Key Concepts

- Mid Price: The reference market price.
- Reservation Price: Inventory-adjusted fair price.
- Optimal Spread: Distance between bid and ask prices.
- Inventory Risk: Penalization for holding large long or short positions.
- Volatility: Drives spread width and risk compensation.

---

## Features

- Python implementation of the Stoikov market making formula
- Simulation using historical price data
- Inventory and profit-and-loss tracking
- Visualization of orders, inventory, and performance
- Codebase structured for future backtesting extensions

---

## Recommended Project Structure

projects/
├── README.md
├── requirements.txt
├── simulate_stoikov.py
├── src/
│   ├── __init__.py
│   ├── strategy.py
│   ├── backtester.py
│   ├── market_data.py
│   ├── portfolio.py
│   └── visualization.py
├── data/
│   └── historical_prices.csv
└── tests/
    └── test_strategy.py

---

## Installation

1. Clone the repository:
   git clone https://github.com/ahoo12/projects.git
   cd projects

2. Create and activate a virtual environment:
   python -m venv venv
   source venv/bin/activate   (Linux / macOS)
   venv\Scripts\activate      (Windows)

3. Install dependencies:
   pip install -r requirements.txt

---

## Usage

Run the simulation script:
python simulate_stoikov.py

The script:
- loads historical price data,
- runs the Stoikov strategy simulation,
- tracks inventory and profit and loss,
- produces data suitable for visualization.

---

## Backtesting Readiness

The project is structured so that:
- strategies can be modularized and swapped,
- historical datasets can be reused,
- performance metrics can be extended.

---

## References

Avellaneda, M., and Stoikov, S. (2008). High-frequency trading in a limit order book.
