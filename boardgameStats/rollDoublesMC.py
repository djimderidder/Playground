import random
import re
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

def simulate_dice_rolls(dice_groups, reroll_bonus_dict, max_dc, max_rerolls, max_single_reroll, num_games=1000):
    def roll_dice(dice_groups):
        """Roll all dice in the given dice groups."""
        return [random.randint(1, sides) for count, sides in dice_groups for _ in range(count)]

    def calculate_bonus(rolls):
        """Calculate the bonus based on the counts of identical rolls."""
        counts = [rolls.count(x) for x in set(rolls)]
        max_match = max(counts, default=1)
        return reroll_bonus_dict.get(max_match, 0)

    def find_best_reroll(rolls):
        """Find the best dice to reroll based on the reroll strategy."""
        best_value = -float('inf')
        best_reroll_indices = []
        for roll_value in set(rolls):
            indices = [i for i, v in enumerate(rolls) if v == roll_value]
            match_count = len(indices)
            if match_count > 1:  # Only reroll if there are at least doubles
                reroll_cost = sum(rolls[i] for i in indices)
                reroll_gain = reroll_bonus_dict.get(match_count, 0) - reroll_cost
                if reroll_gain > best_value:
                    best_value = reroll_gain
                    best_reroll_indices = indices
        return best_reroll_indices

    def find_furthest_from_average_die(rolls, dice_groups):
        """Find the index of the die furthest from its average roll."""
        # Precompute averages and index mappings
        averages = []
        index_to_sides = []
        for count, sides in dice_groups:
            averages.extend([sides / 2 + 0.5] * count)
            index_to_sides.extend([sides] * count)

        furthest_index = -1
        max_distance = -float('inf')

        for i, roll in enumerate(rolls):
            distance = abs(roll - averages[i])
            if distance > max_distance:
                max_distance = distance
                furthest_index = i

        return furthest_index, index_to_sides[furthest_index]

    probabilities = []
    average_rerolls = []

    for dc in range(1, max_dc + 1):
        success_count = 0
        total_rerolls = 0

        for _ in range(num_games):
            rolls = roll_dice(dice_groups)
            total = sum(rolls) + calculate_bonus(rolls)
            rerolls = 0
            single_rerolls = 0

            # Group rerolls
            while total < dc and rerolls < max_rerolls:
                reroll_indices = find_best_reroll(rolls)
                if not reroll_indices:  # No valid rerolls
                    break

                # Perform the reroll
                for idx in reroll_indices:
                    rolls[idx] = random.randint(1, dice_groups[0][1])  # Assumes all dice in group have same sides
                total = sum(rolls) + calculate_bonus(rolls)
                rerolls += 1

            # Single dice rerolls
            while total < dc and single_rerolls < max_single_reroll:
                furthest_index, sides = find_furthest_from_average_die(rolls, dice_groups)
                if furthest_index == -1:  # No dice to reroll
                    break

                # Reroll the selected die
                rolls[furthest_index] = random.randint(1, sides)
                total = sum(rolls) + calculate_bonus(rolls)
                single_rerolls += 1

            if total >= dc:
                success_count += 1
                total_rerolls += rerolls + single_rerolls

        # Calculate statistics for this DC
        probabilities.append(success_count / num_games)
        average_rerolls.append(total_rerolls / success_count if success_count > 0 else 0)

    return average_rerolls, probabilities



def extract_dice_counts(dice_string):
    # Define the dice types you want to extract
    dice_types = ['d8', 'd6', 'd4']
    
    # Initialize a dictionary to store the counts
    dice_counts = {dice: 0 for dice in dice_types}
    
    # Use regular expressions to find all dice rolls in the string
    matches = re.findall(r'(\d+)d(\d+)', dice_string)
    
    # Update the counts for each dice type found
    for count, dice in matches:
        dice_type = f'd{dice}'
        if dice_type in dice_counts:
            dice_counts[dice_type] += int(count)
    
    # Return the counts in the order of d8, d6, d4
    return [dice_counts['d8'], dice_counts['d6'], dice_counts['d4']]


# Configuration for reroll bonuses
reroll_bonuses = {2: 2, 3: 5, 4: 10}  # Bonuses for doubles, triples, etc.
max_dc_extended = 30  # Maximum DC to evaluate
max_rerolls_allowed = 2  # Maximum number of rerolls
max_single = 0
num_simulations = 10000  # Number of simulated games per DC
'''
# Mixed dice configurations
dice_configurations = {
    "3d4": [(3, 4)],
    "1d6 + 2d4": [(1, 6), (2, 4)],
    "2d6 + 1d4": [(2, 6), (1, 4)],
    "3d6": [(3, 6)],
    "1d8 + 2d4": [(1, 8), (2, 4)],
    "1d8 + 1d6 + 1d4": [(1, 8),(1, 6),(1, 4)],
    "1d8 + 2d6": [(1, 8),(2, 6)],
    "2d8 + 1d4": [(2, 8),(1, 4)],
    "2d8 + 1d6": [(2, 8),(1, 6)],
    "3d8 + 1d6": [(3, 8)]
}

dice_configurations = {
    "4d4": [(4, 4)],
    "1d6 + 3d4": [(1, 6), (3, 4)],
    "2d6 + 2d4": [(2, 6), (2, 4)],
    "3d6 + 1d4": [(3, 6), (1, 4)],
    "4d6": [(4, 6)],
    "1d8 + 3d4": [(1, 8), (3, 4)],
    "1d8 + 1d6 + 2d4": [(1, 8),(1, 6),(2, 4)],
    "1d8 + 2d6 + 1d4": [(1, 8),(2, 6),(1, 4)],
    "1d8 + 3d6": [(1, 8),(3, 6)],
    "2d8 + 2d4": [(2, 8),(2, 4)],
    "2d8 + 1d6 + 1d4": [(2, 8),(1, 6),(1, 4)],
    "2d8 + 2d6": [(2, 8),(2 ,6)],
    "3d8 + 1d4": [(3, 8),(1, 4)],
    "3d8 + 1d6": [(3, 8),(1, 6)],
    "4d8": [(4,8)]
}
'''
dice_configurations = {"level 4 4":[(1,20),(2,6),(1,4)],
                       "level 5 4":[(1,20),(1,8),(2,4)],
                       "level 6 4":[(1,20),(1,8),(1,6),(1,4)],
                       "level 7 4":[(1,20),(2,8),(1,4)],
                       "level 8 4":[(1,20),(4,4)]}

# Simulate reroll statistics and plot results
# Combined plot for probabilities
plt.figure(figsize=(10, 6))
for label, dice_group in dice_configurations.items():
    _, probabilities = simulate_dice_rolls(
        dice_group, reroll_bonuses, max_dc_extended, max_rerolls_allowed, max_single, num_simulations
    )
    #rgb = extract_dice_counts(label)
    #rgb = ((rgb[0]*50+30)/255,(rgb[1]*50+30)/255,(rgb[2]*50+30)/255)
    #plt.plot(range(1, max_dc_extended + 1), probabilities, color=rgb, label=label)
    plt.plot(range(1, max_dc_extended + 1), probabilities, label=label)

plt.title("Probability of Success vs DC (Monte Carlo Simulation) with set roll="+str(max_rerolls_allowed)+", single="+str(max_single))
plt.xlabel("DC (Difficulty Class)")
plt.ylabel("Probability of Success")
plt.grid(alpha=0.5)
plt.legend(title="Dice Configurations")
plt.show()
'''
# Combined plot for average rerolls
plt.figure(figsize=(10, 6))
for label, dice_group in dice_configurations.items():
    average_rerolls, _ = simulate_dice_rolls(
        dice_group, reroll_bonuses, max_dc_extended, max_rerolls_allowed, num_simulations
    )
    rgb = extract_dice_counts(label)
    rgb = ((rgb[0]*50+30)/255,(rgb[1]*50+30)/255,(rgb[2]*50+30)/255)
    plt.plot(range(1, max_dc_extended + 1), average_rerolls, color=rgb, label=label)

plt.title("Average Rerolls vs DC (Monte Carlo Simulation)")
plt.xlabel("DC (Difficulty Class)")
plt.ylabel("Average Rerolls Needed")
plt.grid(alpha=0.5)
plt.legend(title="Dice Configurations")
plt.show()
'''
