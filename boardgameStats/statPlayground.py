import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict

# Define dice configurations for levels and scores
level_dice_configurations = {
    1: [(8, 1)],       # Level 1: 1d8
    2: [(4, 2)],       # Level 2: 2d4
    3: [(4, 1), (6, 1)],  # Level 3: 1d4 + 1d6
    4: [(6, 2)],       # Level 4: 2d6
    5: [(8, 1), (4, 1)],  # Level 5: 1d8 + 1d4
    6: [(8, 1), (6, 1)],  # Level 6: 1d8 + 1d6
    7: [(8, 2)],       # Level 7: 2d8
    8: [(4, 3)],       # Level 8: 3d4
}

score_dice_configurations = {
    1: [(4, 2)],       # Score 1: 2d4
    2: [(4, 1), (6, 1)],  # Score 2: 1d4 + 1d6
    3: [(6, 2)],       # Score 3: 2d6
    4: [(8, 1), (4, 1)],  # Score 4: 1d8 + 1d4
    5: [(8, 1), (6, 1)],  # Score 5: 1d8 + 1d6
    6: [(8, 2)],       # Score 6: 2d8
}

# Roll a list of dice; return a list of dicts so we keep "sides" with each value
def roll_dice(dice_config):
    rolls = []
    for sides, count in dice_config:
        for _ in range(count):
            rolls.append({"sides": sides, "value": np.random.randint(1, sides + 1)})
    return rolls

def _current_result(rolls, mode):
    vals = [d["value"] for d in rolls]
    if mode == "sum":
        return sum(vals)
    elif mode == "max":
        return max(vals)
    else:
        raise ValueError("mode must be 'sum' or 'max'")
        
def _find_sets(rolls):
    """Return {face_value: [indices]} for any face_value that appears >= 2 times."""
    buckets = defaultdict(list)
    for i, d in enumerate(rolls):
        buckets[d["value"]].append(i)
    return {v: idxs for v, idxs in buckets.items() if len(idxs) > 1}

# Function to calculate the temporary bonus for a set reroll
def calculate_temporary_set_bonus(count):
    if count == 2:  # Double
        return 1
    elif count == 3:  # Triple
        return 3
    elif count >= 4:  # Quadruple
        return 5
    return 0

# Function to simulate a single game
def simulate_game(level_dice, score_dice, set_rerolls, single_rerolls, dc_range, mode="sum"):
    rolls = roll_dice(level_dice) + roll_dice(score_dice)

    permanent_bonus = 0
    reroll_results = [_current_result(rolls, mode) + permanent_bonus]

    rerolls_left = set_rerolls
    single_rerolls_left = single_rerolls

    while rerolls_left > 0 or single_rerolls_left > 0:

        # ----- SET REROLLS -----
        did_set_reroll = False
        while rerolls_left > 0:
            sets = _find_sets(rolls)
            if not sets:
                break   # stop looking, but keep rerolls_left for later loops

            # Pick best set
            def bonus_for(value):
                return calculate_temporary_set_bonus(len(sets[value]))
            best_value = max(sets.keys(), key=bonus_for)
            idxs = sets[best_value]
            temp_bonus = calculate_temporary_set_bonus(len(idxs))

            for i in idxs:
                sides = rolls[i]["sides"]
                rolls[i]["value"] = np.random.randint(1, sides + 1)

            permanent_bonus += temp_bonus
            rerolls_left -= 1
            did_set_reroll = True
            reroll_results.append(_current_result(rolls, mode) + permanent_bonus)

        if did_set_reroll:
            continue  # check for new sets

        # ----- SINGLE REROLLS -----
        if single_rerolls_left > 0:
            min_value = min(d["value"] for d in rolls)
            i = next(i for i, d in enumerate(rolls) if d["value"] == min_value)
            sides = rolls[i]["sides"]
            rolls[i]["value"] = np.random.randint(1, sides + 1)

            single_rerolls_left -= 1
            reroll_results.append(_current_result(rolls, mode) + permanent_bonus)
            continue

        break

    return max(reroll_results), rerolls_left, single_rerolls_left

# Function to perform the Monte Carlo simulation
def monte_carlo_simulation(level_dice, set_rerolls, single_rerolls, trials=1000, dc_range = range(5, 35), mode="sum"):
    probabilities = {score: [] for score in range(1, 7)}

    for score in range(1, 7):
        score_dice = score_dice_configurations[score]
        success_counts = {dc: 0 for dc in dc_range}

        for _ in range(trials):
            final_roll, _, _ = simulate_game(level_dice, score_dice, set_rerolls, single_rerolls, dc_range, mode=mode)
            for dc in dc_range:
                if final_roll >= dc:
                    success_counts[dc] += 1

        probabilities[score] = [success_counts[dc] / trials for dc in dc_range]

    return dc_range, probabilities

# Plotting function
def plot_probabilities(dc_range, probabilities, sets, singles):
    plt.figure(figsize=(7, 7))
    for score, probs in probabilities.items():
        plt.plot(dc_range, probs, label=f"Ability Score {score}")
    plt.xlabel("Difficulty Check (DC)")
    plt.hlines(0.05,1,35,'k','--')
    plt.hlines(0.95,1,35,'k','--')
    if sets==0 and singles==0:
        plt.hlines(0.75,1,35,'k','--')
        plt.hlines(0.5,1,35,'k','--')
        plt.hlines(0.25,1,35,'k','--')
    plt.ylabel("Probability of Success")
    plt.title("Probability of Success for Different Ability Scores with sets="+str(sets)+"; single="+str(singles))
    plt.legend()
    plt.grid(True)
    plt.ylim([0,1])
    plt.xlim([min(dc_range),max(dc_range)])
    plt.xticks(np.arange(min(dc_range), max(dc_range), 2.0))
    plt.show()
    
"""
def plot_probabilities(dc_range, probabilities, sets, singles):
    plt.figure(figsize=(7, 7))
    for score, probs in probabilities.items():
        # Exclude points where probability is zero
        filtered_dc = [dc for dc, prob in zip(dc_range, probs) if prob > 0]
        filtered_probs = [1 / prob for prob in probs if prob > 0]
        plt.plot(filtered_dc, filtered_probs, label=f"Ability Score {score}")
    plt.xlabel("Difficulty Check (DC)")
    plt.ylabel("Inverse Probability (1/Probability)")
    plt.title(f"Inverse Probability of Success for Different Ability Scores\nwith sets={sets}; single={singles}")
    plt.legend()
    plt.ylim([0,100])
    plt.grid(True)
    plt.show()
"""

# Example usage
skill_level = 4  # Example level
level_dice = level_dice_configurations[skill_level]
set_rerolls = 20
single_rerolls = 0
trials = 10000

dc_range = range(1, 20) 
# Run simulation
dc_range, probabilities = monte_carlo_simulation(level_dice, set_rerolls, single_rerolls, trials, dc_range = dc_range, mode="max")

# Plot results
plot_probabilities(dc_range, probabilities, set_rerolls, single_rerolls)