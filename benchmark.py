import random
import sys
from multiprocessing import Pool
from Wordle import words, allowed, get_colors, gather_info

# Plays every game with the opening word. Returns how many games were won in each
# number of guesses (wins[0] is 1 guess, wins[1] is 2, and so on)
def play_all(opener, pool):
    wins = [0] * 6
    groups = [words]    # words that have had the same colors so far

    for turn in range(6):
        if turn == 0:
            guesses = [opener]
        else:
            # Pick a guess for every group, using all CPU cores
            guesses = pool.starmap(gather_info, [(possible, turn) for possible in groups])

        next_groups = []

        for possible, guess in zip(groups, guesses):
            results = {}

            # Group the remaining words by the colors they would give
            for word in possible:
                if word == guess:
                    wins[turn] += 1
                else:
                    colors = tuple(get_colors(guess, word))
                    results.setdefault(colors, []).append(word)

            next_groups += results.values()

        groups = next_groups

    assert sum(wins) + sum(len(possible) for possible in groups) == len(words)
    return wins

# Average guesses in the games that were won
def average(wins):
    return sum(turn * count for turn, count in enumerate(wins, 1)) / sum(wins)

# How many groups the opening word splits the answers into
def count_groups(opener):
    return len({tuple(get_colors(opener, word)) for word in words})

# Finds the opening word that wins the most games, then has the lowest average
# shortcut: only the 10 words that split the answers best play full games, raise it to search deeper
def find_best(pool):
    print(f"Checking {len(allowed)} opening words...")
    scores = pool.map(count_groups, allowed)
    top = sorted(zip(scores, allowed), reverse=True)[:10]

    results = []
    for score, opener in top:
        wins = play_all(opener, pool)
        results.append((-sum(wins), average(wins), opener))
        print(f"{opener}: {score} groups, won {sum(wins) / len(words):.2%}, average {average(wins):.3f}", flush=True)

    return min(results)[2]

if __name__ == "__main__":
    # Use the opening word typed after the command, or ask for one
    if len(sys.argv) > 1:
        opener = sys.argv[1].upper()
        if opener != "BEST" and opener not in allowed:
            sys.exit(f"{opener} is not in guesses.txt")
    else:
        question = "Enter a starting word, BEST to find the best one, or press Enter for a random one: "
        opener = input(question).upper()
        while opener and opener != "BEST" and opener not in allowed:
            print("Your starting word must be a valid word")
            opener = input(question).upper()
        opener = opener or random.choice(words)

    with Pool() as pool:
        if opener == "BEST":
            opener = find_best(pool)

        print(f"Opening word: {opener}")
        wins = play_all(opener, pool)

    won = sum(wins)
    lost = len(words) - won

    for turn, count in enumerate(wins, 1):
        print(f"{turn} guesses: {count:5} ({count / len(words):.2%})")
    print(f"Failed:    {lost:5} ({lost / len(words):.2%})")

    print(f"Won {won} of {len(words)} games ({won / len(words):.2%})")
    print(f"Average guesses when it won: {average(wins):.2f}")
