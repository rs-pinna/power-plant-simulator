import numpy as np
import random
import pickle


# Save the Q-table
def save_model(agent, filename):
    with open(filename, "wb") as file:
        pickle.dump(agent.q_table, file)
    print(f"Model saved to {filename}")


# Load the Q-table
def load_model(agent, filename):
    with open(filename, "rb") as file:
        agent.q_table = pickle.load(file)
    print(f"Model loaded from {filename}")


# Define the simulator wrapper
class SimulatorWrapper:
    def __init__(self, simulator, additional_vars):
        """
        Wraps the simulator to allow variable control.
        simulator: An object with attributes `ktarget`, `primarywfr`, `secondarywfr`, and additional variables.
        additional_vars: List of strings representing the names of additional variables in the simulator.
        """
        self.sim = simulator
        self.additional_vars = additional_vars

    def get_state(self):
        """
        Returns the current state of the simulator as a combination of:
        - Additional variables
        - Controllable variables
        """
        additional_state = [getattr(self.sim, var) for var in self.additional_vars]
        controllable_state = [
            self.sim.ktarget,
            self.sim.primarywfr,
            self.sim.secondarywfr,
        ]
        return additional_state + controllable_state

    def step(self, actions):
        """
        Set simulator inputs and get the output.
        actions: [ktarget, primarywfr, secondarywfr].
        Returns:
        - Next state: Combination of additional variables and controllable variables.
        - Reward: Simulator output.
        """
        self.sim.ktarget, self.sim.primarywfr, self.sim.secondarywfr = actions
        reward = (
            self.sim.output()
        )  # Assuming `output()` provides the result of the simulation.
        next_state = self.get_state()
        return next_state, reward


# Define the RL agent
class SimpleRLAgent:
    def __init__(
        self,
        state_size,
        action_ranges,
        learning_rate=0.1,
        discount_factor=0.9,
        exploration_rate=0.8,
        exploration_decay=0.999,
    ):
        self.state_size = state_size
        self.action_ranges = action_ranges
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate
        self.exploration_decay = exploration_decay
        self.q_table = {}

    def get_state_key(self, state):
        # Convert the state to a tuple (rounded to integers for continuous states).
        return tuple(map(int, state))

    def choose_action(self, state):
        state_key = self.get_state_key(state)

        # If the state is not in the Q-table or has no associated actions, explore
        if (
            state_key not in self.q_table
            or not self.q_table[state_key]
            or random.random() < self.exploration_rate
        ):
            return [random.randint(int(r[0]), int(r[1])) for r in self.action_ranges]

        # Exploit: choose the best action for the current state
        return max(self.q_table[state_key], key=self.q_table[state_key].get)

    def update_q_table(self, state, action, reward, next_state):
        state_key = self.get_state_key(state)
        action_key = tuple(action)
        next_state_key = self.get_state_key(next_state)

        if state_key not in self.q_table:
            self.q_table[state_key] = {}
        if action_key not in self.q_table[state_key]:
            self.q_table[state_key][action_key] = 0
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
def train_rl_agent(
    simulator, controllable_ranges, additional_vars, episodes=100, agent=None
):
    """
    Train the RL agent, starting from scratch or resuming an existing agent.
    simulator: The simulator instance.
    controllable_ranges: Ranges of the controllable variables.
    additional_vars: List of additional variables influencing the output.
    episodes: Number of episodes to train.
    agent: An existing agent to resume training (optional).
    Returns:
        The trained agent.
    """
    env = SimulatorWrapper(simulator, additional_vars)
    state_size = len(additional_vars) + len(controllable_ranges)

    # If no agent is provided, create a new one
    if agent is None:
        agent = SimpleRLAgent(state_size, controllable_ranges)

    for episode in range(episodes):
        # Initialize the state
        sim.__random_init__()
        state = env.get_state()
        total_reward = 0

        for _ in range(100):  # Fixed steps per episode
            action = agent.choose_action(state)
            next_state, reward = env.step(action)
            agent.update_q_table(state, action, reward, next_state)
            state = next_state
            total_reward += reward

        agent.decay_exploration()
        print(
            f"Episode {episode + 1}, Exploration Rate: {agent.exploration_rate:.4f}, Total Reward: {total_reward}"
        )

    return agent


# Example simulator
class ExampleSim:
    def __init__(self):
        self.ktarget = 0
        self.primarywfr = 0
        self.secondarywfr = 0
        self.var_a = 1  # Additional variable 1
        self.var_b = 2  # Additional variable 2

    def __random_init__(self):
        self.ktarget = random.randint(0, 10)
        self.primarywfr = random.randint(0, 10)
        self.secondarywfr = random.randint(0, 10)
        self.var_a = random.randint(0, 10000)  # Additional variable 1
        self.var_b = random.randint(0, 10000)  # Additional variable 2

    def output(self):
        # A simple function simulating the output
        self.var_a += int(np.log(self.ktarget + 1))
        self.var_b += int(np.log(self.primarywfr * self.secondarywfr + 1))
        return (
            self.ktarget + self.primarywfr + self.secondarywfr + self.var_a + self.var_b
        )

    """
    (
            -((self.ktarget - 5) ** 2)
            - (self.primarywfr - 3) ** 2
            - (self.secondarywfr - 7) ** 2
            + 10 * self.var_a
            + 5 * self.var_b
        )
        """


# Training the agent
sim = ExampleSim()
controllable_ranges = [
    (0, 10),
    (0, 10),
    (0, 10),
]  # Integer ranges for controllable variables
additional_vars = ["var_a", "var_b"]  # Names of additional variables

resume_training = True
# Load the trained model
if resume_training:
    state_size = len(additional_vars) + len(controllable_ranges)
    agent = SimpleRLAgent(state_size, controllable_ranges)
    load_model(agent, "./models/trained_model.pkl")
else:
    agent = None

# Resume training
agent = train_rl_agent(
    sim, controllable_ranges, additional_vars, episodes=10000, agent=agent
)

save_model(agent, "./models/trained_model.pkl")


# Testing the agent
state = sim.ktarget, sim.primarywfr, sim.secondarywfr, sim.var_a, sim.var_b
action = agent.choose_action(state)
print(f"Best action for initial state {state}: {action}")
