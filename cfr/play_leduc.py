# -------------------------------------------
# AI-WRITTEN CODE FOR PLAYTESTING LEDUC POKER
# -------------------------------------------
# How Leduc poker works:
# 1. Each player antes 1 chip
# 2. Each player is dealt a private card from the deck {J, J, Q, Q, K, K}
# 3. Players take turns betting, raising, calling, or folding, with fixed betting increment of 2 chips
# 4. After the first betting round, a community card is dealt
# 5. Players take turns betting, raising, calling, or folding again, this time with fixed betting increment of 4 chips
# 6. If both players are still in the game, the player with the best hand wins the pot
# 7. Pair beats high card, and the higher card wins in case of a tie
# -------------------------------------------
# Import this file and run train_and_play() to train the bot and play against it in the terminal
# -------------------------------------------


import random
import os

from cfr import CFR
from cfr.leduc_poker import LeducGameState

CARD_NAMES = {1: "J", 2: "Q", 3: "K"}


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def card_display(card):
    return CARD_NAMES.get(card, "?")


def action_name(state, action):
    to_call = abs(state.contribution1 - state.contribution2)
    increment = 2 * len(state.history)

    if action == "C":
        return f"Call {to_call}" if to_call else "Check"

    if action == "R":
        if to_call:
            return f"Raise (pay {to_call + increment})"
        return f"Bet {increment}"

    if action == "F":
        return "Fold"


def display(state, human, balance, log, reveal=False):
    clear()

    human_card = state.card1 if human == 1 else state.card2
    bot_card = state.card2 if human == 1 else state.card1

    human_contribution = (
        state.contribution1 if human == 1
        else state.contribution2
    )

    bot_contribution = (
        state.contribution2 if human == 1
        else state.contribution1
    )

    bot_display = card_display(bot_card) if reveal else "?"
    community = card_display(state.community_card)
    pot = human_contribution + bot_contribution

    print("=" * 48)
    print("                  LEDUC POKER")
    print("=" * 48)
    print(f"  Total profit: {balance:+g} chips")
    print(f"  You are player {human}")
    print()
    print("                    CFR BOT")
    print("                    +-----+")
    print(f"                    |  {bot_display}  |")
    print("                    +-----+")
    print(f"                 Committed: {bot_contribution}")
    print()
    print("    +--------------------------------------+")
    print("    |                                      |")
    print(f"    |   Round: {len(state.history)}/2         Pot: {pot:3}     |")
    print("    |                                      |")
    print("    |               +-----+                |")
    print(f"    |    Community: |  {community}  |                |")
    print("    |               +-----+                |")
    print("    |                                      |")
    print("    +--------------------------------------+")
    print()
    print("                      YOU")
    print("                    +-----+")
    print(f"                    |  {card_display(human_card)}  |")
    print("                    +-----+")
    print(f"                 Committed: {human_contribution}")
    print()
    print("-" * 48)
    print("  ACTION HISTORY")
    print("-" * 48)

    for event in log:
        print(f"  {event}")

    print("-" * 48)


def play_hand(strategy, human=1, balance=0):
    state = LeducGameState()
    log = ["Both players ante 1 chip."]

    while not state.is_terminal():

        # Deal private or community cards
        if state.is_chance_node():
            outcomes = state.chance_outcomes()

            action = random.choices(
                list(outcomes.keys()),
                weights=list(outcomes.values())
            )[0]

            state = state.next_state(action)

            if state.community_card is None:
                log.append("Private cards dealt.")
            else:
                log.append(
                    f"Community card: "
                    f"{card_display(state.community_card)}"
                )

            continue

        player = state.current_player()
        actions = state.legal_actions()

        display(state, human, balance, log)

        if player == human:
            print("\n  YOUR TURN\n")

            for i, action in enumerate(actions, start=1):
                print(f"  [{i}] {action_name(state, action)}")

            while True:
                choice = input("\n  Select action: ").strip()

                if choice.isdigit():
                    index = int(choice) - 1

                    if 0 <= index < len(actions):
                        action = actions[index]
                        break

                print("  Invalid action. Try again.")

            log.append(f"You: {action_name(state, action)}")

        else:
            probabilities = strategy[state.infoset()]

            action = random.choices(
                list(probabilities.keys()),
                weights=list(probabilities.values())
            )[0]

            log.append(f"Bot: {action_name(state, action)}")

        state = state.next_state(action)

    reward = state.outcome(human)

    showdown = not state.history[-1].endswith("F")

    display(
        state,
        human,
        balance + reward,
        log,
        reveal=showdown
    )

    if reward > 0:
        print(f"\n  YOU WIN! +{reward:g} chips")
    elif reward < 0:
        print(f"\n  YOU LOSE! {reward:g} chips")
    else:
        print("\n  TIE! Pot split.")

    return reward


def play(strategy):
    balance = 0
    hands = 0
    wins = 0
    losses = 0
    ties = 0

    while True:
        human = 1 + hands % 2

        reward = play_hand(strategy, human, balance)

        balance += reward
        hands += 1

        wins += reward > 0
        losses += reward < 0
        ties += reward == 0

        print("\n" + "=" * 48)
        print("  SESSION STATISTICS")
        print("=" * 48)
        print(f"  Hands played:   {hands}")
        print(f"  Wins:           {wins}")
        print(f"  Losses:         {losses}")
        print(f"  Ties:           {ties}")
        print(f"  Total profit:   {balance:+g} chips")
        print(f"  Profit / hand:  {balance / hands:+.4f}")
        print("=" * 48)

        if input("\n  Play again? [Y/n]: ").lower() == "n":
            break



def train_and_play(iterations: int = 300):
    cfr = CFR(LeducGameState)
    print(f"Training CFR bot for {iterations} iterations...")
    for i in range(iterations):
        cfr.train(1)
        clear()
        print(f"Completed {i + 1} iterations of {iterations}")
    play(cfr.average_strategy)