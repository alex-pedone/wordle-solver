# Wordle Solver

A Wordle game for the terminal, written in Python. Play it yourself or let the solver play for you.

## Run it

```bash
pip install colorama
python Wordle.py
```

If you use the solver, you can type a starting word or press Enter to use `TARSE`.

There are two word lists:

- `words.txt`: the 3,103 words that can be the answer. It has Wordle's original answers, words the New York Times added later, and other common words that could be answers.
- `guesses.txt`: the 14,855 words you and the solver can guess.

Green means the letter is in the word, and it's in the right spot. Yellow means the letter is in the word, but it's in the wrong spot. Blue means the letter isn't in the word, or it's an extra copy of a letter. For example, if the answer is `WORLD` and you guess `HELLO`, the first L is blue because `WORLD` only has one L.

## How the solver works

After each guess, it removes every word that couldn't be the answer because it doesn't match the color results.

For example, if the answer is `TREND` and the solver guesses `FRONT`:

| F | R | O | N | T |
|---|---|---|---|---|
| 🟦 | 🟩 | 🟦 | 🟩 | 🟨 |

- **F** and **O** aren't in the word.
- **R** and **N** are in the right spots.
- **T** is in the word, but not at the end.

Only 2 of the 3,103 possible answers match those colors: `TREND` and `TRUNK`. A word like `TRAIN` is removed because its N is in a different spot.

The first guess is the starting word. After that, it picks the next guess by:

1. **More than 500 possible words left:** choosing the word with the most common remaining letters.
2. **500 or fewer left:** choosing an "intermediary" word from `guesses.txt` that best splits up the remaining options, even if that word can't be the answer. This further reduces the number of words the answer could be.

With only one or two words left, or on the last guess, it picks a word that could be the answer.

The solver uses a strategy originally developed for the game Mastermind: guess the word that splits the remaining answers into the most groups, even if it can't be the answer itself. I learned this method while building the project. Starting with `TARSE`, it solves all 3,103 words within six guesses, with an average of 3.54.

## Benchmark

```bash
python benchmark.py
```

This plays a game for every possible answer and shows how many guesses each one took. You can type a starting word, press Enter for a random one, or type `best` to search for the best one, which takes a few minutes. The search ranks every word in `guesses.txt` by how well it splits the answers, then plays every game with the top 10.

Results with `TARSE`:

| Guesses | Games |
|---|---|
| 1 | 0.00% |
| 2 | 2.13% |
| 3 | 47.44% |
| 4 | 45.44% |
| 5 | 4.71% |
| 6 | 0.29% |
| Failed | 0.00% |

## Planned

- A reinforcement learning solver to compare with this one. 

## AI Usage

AI was used to write the benchmark script.
