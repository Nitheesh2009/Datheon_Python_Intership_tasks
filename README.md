# Python Mini Projects

Two terminal-based projects built with Python.

## 1. Hangman Game
Guess the hidden word letter by letter within 6 wrong attempts.

- ASCII gallows art that updates after each mistake
- No penalty for repeated or invalid guesses
- Random words with a built-in backup list
- Victory and defeat screens, with a play-again option

Run:
```bash
cd Hangman
python hangman.py
```
Optional: add a [word list](https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english-no-swears.txt) as `words.txt` in the `Hangman` folder.

## 2. Investment Portfolio Tracker
Track stock holdings and see your gain or loss.

- Checks tickers against the S&P 500 list
- Gets prices with `yfinance`, with manual entry as a fallback
- Shows invested amount, current value and gain/loss
- Saves results to `portfolio_summary.csv`

Run:
```bash
cd Portfolio
pip install yfinance
python portfolio.py
```
Data source: [S&P 500 companies dataset](https://github.com/datasets/s-and-p-500-companies)

## Concepts Used
Functions, loops, sets, dictionaries, file handling, the `csv` module and error handling.

## Author
Nitheesh Kumar R
