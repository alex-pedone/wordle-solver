import random
from colorama import Fore, Back, Style, init
init()

words = open("words.txt").read().split()        # words that can be the answer
allowed = open("guesses.txt").read().split()    # words that can be guessed
word = random.choice(words)
guess = ""
guesses = 6

#Determines to colors to give to each letter
#Green for correct letter in the correct spots
#Yellow for correct letters in the wrong spots
#Blue for letters not in the word
def get_colors(guess, word):
    colors = [Back.BLUE] * 5
    left = list(word)
    
    for i in range(5):
        if guess[i] == word[i]:
            colors[i] = Back.GREEN
            left.remove(guess[i])
    
    for i in range(5):
        if colors[i] == Back.BLUE and guess[i] in left:
            colors[i] = Back.YELLOW
            left.remove(guess[i])

    return colors

#Shows the guess with the proper colors applied to each letter
def apply_colors(guess, colors):
    for i in range(5):
            print(colors[i] + guess[i], Style.RESET_ALL, end=" ")
    print(Style.RESET_ALL)

#Determines the best guess by finding the word that maximizes the sum of letter
#frequency of each letter in the remaining possible words
def best_guess(possible):
    counts = {}
    for word in possible:
        for letter in set(word):
            counts[letter] = counts.get(letter, 0) + 1

    # calculates the points for a word based on the frequency of its letters in the possible words
    def points(word):
        return sum(counts[letter] for letter in set(word))

    return max(possible, key=points)

#Determines the best guess by finding the word that maximizes the information gained from the guess
#It evaluates each possible guess by simulating the colors it would produce against the remaining possible words
def gather_info(possible, turn):
    # too many words to check, so the solver uses letter frequency instead
    if len(possible) > 500:
        return best_guess(possible)

    # too little words left or if it's the last run, so guess a word that could be the answer
    if len(possible) <= 2 or turn == 5:
        return possible[0]

    def groups(guess):
        results = set()

        for w in possible:
            colors = get_colors(guess, w)
            results.add(tuple(colors))

        could_win = guess in possible
        return (len(results), could_win)

    return max(allowed, key=groups)

# The solver guesses based on the best possible split of remaining possible words.
# It tries to maxmize the information gained from each guess to reduce the amount of possible words left.
# the solver will fallback to using the best_guess function when the number of possible words is still large.
# The first guess is always the opener.
def solver(opener):
    possible = words
    
    for turn in range(6):
        if turn == 0:
            guess = opener
        else:
            guess = gather_info(possible, turn)
        colors = get_colors(guess, word)
        apply_colors(guess, colors)

        if guess == word:
            print(f"solver got it in {turn + 1} guesses")
            return

        possible = [w for w in possible if get_colors(guess, w) == colors]
        print(f"{len(possible)} possible words left")

    print("Solver ran out of guesses.")


if __name__ == "__main__":
    print("Welcome to Wordle")
    print("\n")

    print("Do you want to use the solver? (yes/no)")
    use_solver = input().lower()

    # Manual game loop for the player to guess.
    while guess != word and guesses > 0:
        if use_solver == "yes":
            # TARSE is the best starting word found by benchmark.py, rerun it if the word lists change
            question = "Enter a starting word, or press Enter for TARSE: "
            opener = input(question).upper() or "TARSE"
            while opener not in allowed:
                print("Your starting word must be a valid word")
                opener = input(question).upper() or "TARSE"

            solver(opener)
            break

        else:
            guess = input("Enter your guess (5 letters): ").upper()

            if len(guess) != 5:
                print("Your guess must be 5 letters long")
                continue

            elif guess not in allowed:
                print("Your guess must be a valid word")
                continue

            colors = get_colors(guess, word)
            apply_colors(guess, colors)

            if guess == word:
                print("Correct!")
                break
            else:
                guesses -= 1
                print(f"Incorrect, you have {guesses} guesses left")
                if guesses == 0:
                    print("You've run out of guesses!")
                    break

    print(f"The word was: {word}")


