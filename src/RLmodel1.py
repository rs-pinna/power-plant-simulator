import numpy as np
import random


# Define the simulator wrapper
class SimulatorWrapper:
    def __init__(self, simulator):
        """
        Wraps the simulator to allow variable control.
        simulator: An object with attributes `ktarget`, `primarywfr`, `secondarywfr`.
        """
        self.sim = simulator

    def step(self, actions):
        """
        Set simulator inputs and get the output.
        actions: [ktarget, primarywfr, secondarywfr] (all integers).
        Returns the simulator output as reward.
        """
        self.sim.ktarget, self.sim.primarywfr, self.sim.secondarywfr = actions
        return (
            self.sim.output()
        )  # Assuming `output()` provides the result of the simulation.


# Define the RL agent
class SimpleRLAgent:
    def __init__(
        self,
        var_ranges,
        learning_rate=0.1,
        discount_factor=0.9,
        exploration_rate=1.0,
        exploration_decay=0.99,
    ):
        self.var_ranges = var_ranges
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate
        self.exploration_decay = exploration_decay
        self.q_table = {}

    def get_state_key(self, state):
        return tuple(state)

    def choose_action(self, state):
        state_key = self.get_state_key(state)

        # If the state is not in the Q-table or has no associated actions, explore
        if state_key not in self.q_table or not self.q_table[state_key]:
            return [random.randint(int(r[0]), int(r[1])) for r in self.var_ranges]

        if random.random() < self.exploration_rate:
            # Explore: choose random integer actions
            return [random.randint(int(r[0]), int(r[1])) for r in self.var_ranges]
        else:
            # Exploit: choose the best action from the Q-table
            return max(self.q_table[state_key], key=self.q_table[state_key].get)

    def update_q_table(self, state, action, reward, next_state):
        state_key = self.get_state_key(state)
        action_key = tuple(action)
        next_state_key = self.get_state_key(next_state)

        if state_key not in self.q_table:
            self.q_table[state_key] = {}
        if action_key not in self.q_table[state_key]:
            self.q_table[state_key][action_key] = 0

        # Ensure next_state_key exists in Q-table
        if next_state_key not in self.q_table:
            self.q_table[next_state_key] = {}

        # Calculate the maximum Q-value for the next state
        max_next_q = max(self.q_table[next_state_key].values(), default=0)

        # Update Q-value using the Bellman equation
        self.q_table[state_key][action_key] += self.learning_rate * (
            reward
            + self.discount_factor * max_next_q
            - self.q_table[state_key][action_key]
        )

    def decay_exploration(self):
        self.exploration_rate *= self.exploration_decay


# Train the RL agent
def train_rl_agent(simulator, var_ranges, episodes=100):
    env = SimulatorWrapper(simulator)
    agent = SimpleRLAgent(var_ranges)

    for episode in range(episodes):
        # Start with random state
        state = [random.randint(int(r[0]), int(r[1])) for r in var_ranges]
        total_reward = 0

        for _ in range(100):  # Fixed steps per episode
            action = agent.choose_action(state)
            reward = env.step(action)
            next_state = action  # Assume action transitions to next state
            agent.update_q_table(state, action, reward, next_state)
            state = next_state
            total_reward += reward

        agent.decay_exploration()
        print(f"Episode {episode + 1}, Total Reward: {total_reward}")

    return agent


# Example usage
# Assuming sim has attributes `ktarget`, `primarywfr`, `secondarywfr` and a method `output()`.
class ExampleSim:
    def __init__(self):
        self.ktarget = 0
        self.primarywfr = 0
        self.secondarywfr = 0

    def output(self):
        # A simple function simulating the output
        return (
            -((self.ktarget - 5) ** 2)
            - (self.primarywfr - 3) ** 2
            - (self.secondarywfr - 7) ** 2
            + 100
        )


sim = ExampleSim()
variable_ranges = [
    (0.9, 1.1),
    (0, 1e4),
    (0, 1e4),
]  # Define integer ranges for ktarget, primarywfr, secondarywfr
agent = train_rl_agent(sim, variable_ranges)

# Test the agent
state = [random.randint(int(r[0]), int(r[1])) for r in variable_ranges]
action = agent.choose_action(state)
print(f"Best action for initial state {state}: {action}")
