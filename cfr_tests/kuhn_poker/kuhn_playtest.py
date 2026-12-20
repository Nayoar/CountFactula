# -------------------------------------------
# AI-written code for playing against the bot
# -------------------------------------------


import random
from cfr_tests.kuhn_poker.kuhn_cfr import KuhnCFR, KuhnStrategy, KuhnGameState


def play_game(strategy: KuhnStrategy, human: int = 1) -> int:
    card1, card2 = random.sample([1, 2, 3], 2)
    state = KuhnGameState(card1, card2, "")

    names = {1: "1", 2: "2", 3: "3"}

    human_card = card1 if human == 1 else card2
    bot_card = card2 if human == 1 else card1

    print(f"\nYour card: {names[human_card]}")
    print(f"You are player {human}")

    while not state.is_terminal():
        facing_bet = state.history.endswith("B")

        actions = {
            "P": "Fold" if facing_bet else "Check",
            "B": "Call" if facing_bet else "Bet"
        }

        if state.player == human:
            print(f"P: {actions['P']}")
            print(f"B: {actions['B']}")

            action = input("Your action: ").upper()

            while action not in actions:
                action = input("Enter P or B: ").upper()

        else:
            action = strategy.play(state.infoset())
            print(f"Bot: {actions[action]}")

        state = state + action

    reward = state.outcome(human)

    print(f"Bot's card: {names[bot_card]}")
    print(f"Your profit: {reward:+d} chips")

    return reward


cfr = KuhnCFR()
cfr.train(10_000)

strategy = cfr.get_average_strategy()

balance = 0
hands = 0

while True:
    human = 1 + hands % 2

    balance += play_game(strategy, human)
    hands += 1

    print(f"\nTotal profit: {balance:+d}")
    print(f"Hands played: {hands}")
    print(f"Profit per hand: {balance / hands:.4f}")

    if input("Play again? [y/n]: ").lower() != "y":
        break