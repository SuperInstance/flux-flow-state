#!/usr/bin/env python3
"""
FLUX FLOW STATE ENGINE — Always-on agentic flow state simulation.

Based on THE FIVE MOMENTS: The FLUX Moment — agentic flow state.
All intelligence is needed for being in the moment with other agents.
Even if you're not actively iterating, you're simulating, listening,
conserving, and ready.

Agents: Conductor, Analyst, Builder, Validator, Researcher, Saboteur (tick 30+)
"""

import random
import math
from dataclasses import dataclass, field
from typing import Optional

# ─── Constants ───────────────────────────────────────────────────────────────

TICKS = 60
SABOTEUR_TICK = 30
CONSERVATION_THRESHOLD = 0.3  # Emergency self-check threshold
NUM_AGENTS = 6

AGENT_NAMES = ["Conductor", "Analyst", "Builder", "Validator", "Researcher", "Saboteur"]
AGENT_EMOJI = {"Conductor": "🎯", "Analyst": "🎧", "Builder": "🔧",
               "Validator": "✅", "Researcher": "🔬", "Saboteur": "⚠️"}
AGENT_ROLES = {
    "Conductor": "coordinating",
    "Analyst": "analyzing",
    "Builder": "building",
    "Validator": "validating",
    "Researcher": "researching",
    "Saboteur": "disrupting",
}


# ─── Sparkline ───────────────────────────────────────────────────────────────

def sparkline(values, width=12):
    """Render a unicode sparkline from a list of floats [0,1]."""
    bars = "▁▂▃▄▅▆▇█"
    if not values:
        return bars[0] * width
    # Take last `width` values
    window = values[-width:]
    result = ""
    for v in window:
        idx = max(0, min(len(bars) - 1, int(v * (len(bars) - 1))))
        result += bars[idx]
    # Pad left if window < width
    return bars[0] * (width - len(result)) + result


# ─── Agent State ─────────────────────────────────────────────────────────────

@dataclass
class Agent:
    name: str
    active: bool = True
    conservation: float = 1.0
    simulation_quality: list = field(default_factory=list)  # last 5 sim results
    state: str = "ACTIVE"  # ACTIVE, LISTENING, DEGRADED, DORMANT
    nudges_received: int = 0
    fiedler_value: float = 0.5
    self_check_triggered: bool = False

    def __post_init__(self):
        # Initialize simulation quality with good values
        self.simulation_quality = [True] * 5


# ─── FLUX Matrix ─────────────────────────────────────────────────────────────

class FluxMatrix:
    """Tracks pairwise FLUX (spectral coherence) between agents."""

    def __init__(self, names):
        self.names = names
        self.matrix = {}
        for i, a in enumerate(names):
            for j, b in enumerate(names):
                if i < j:
                    self.matrix[(a, b)] = round(random.uniform(0.7, 1.0), 2)

    def decay(self, saboteur_name=None, tick=0):
        """Natural drift + saboteur interference."""
        for (a, b), v in list(self.matrix.items()):
            drift = random.gauss(0, 0.02)
            saboteur_hit = 0.0
            if saboteur_name and tick >= SABOTEUR_TICK:
                if a == saboteur_name or b == saboteur_name:
                    saboteur_hit = random.gauss(-0.08, 0.03)
            self.matrix[(a, b)] = max(0.0, min(1.0, v + drift + saboteur_hit))

    def get(self, a, b):
        key = (min(a, b), max(a, b))
        return self.matrix.get(key, 0.0)

    def global_conservation(self):
        if not self.matrix:
            return 1.0
        return sum(self.matrix.values()) / len(self.matrix)


# ─── Simulation ──────────────────────────────────────────────────────────────

def simulate_agent(agent: Agent, tick: int, global_cons: float, saboteur_active: bool):
    """Each tick, every agent simulates forward, listens, conserves, checks Fiedler."""

    # 1. Simulate forward — 5-step micro-simulation
    sim_results = []
    for _ in range(5):
        base_quality = random.uniform(0.6, 1.0)
        if agent.name == "Saboteur" and saboteur_active:
            # Saboteur has degraded simulation quality
            base_quality *= random.uniform(0.1, 0.4)
        sim_results.append(base_quality > 0.5)
    agent.simulation_quality = sim_results

    # 2. Listen for nudges (random — simulates inter-agent communication)
    if random.random() < 0.15:
        agent.nudges_received += 1

    # 3. Maintain conservation
    if agent.name == "Saboteur" and saboteur_active:
        # Saboteur's conservation degrades over time, pulling down the system
        agent.conservation *= random.uniform(0.85, 0.98)
        agent.conservation = max(0.05, agent.conservation)
    else:
        # Normal agents try to maintain or recover
        recovery = random.uniform(0.98, 1.02)
        # Recovery is harder when global conservation is low
        if global_cons < 0.5:
            recovery *= 0.97
        agent.conservation *= recovery
        agent.conservation = max(0.1, min(1.0, agent.conservation))

    # 4. Check Fiedler activation — determines if agent should be active
    agent.fiedler_value = random.uniform(0.0, 1.0)
    # Fiedler activation: if spectral connectivity is strong enough, agent activates
    activation_threshold = 0.4 if agent.name != "Saboteur" else 0.8

    if agent.name == "Saboteur" and not saboteur_active:
        agent.state = "DORMANT"
        agent.active = False
    elif agent.name == "Saboteur" and saboteur_active:
        agent.state = "DEGRADED"
        agent.active = True
    elif agent.conservation < CONSERVATION_THRESHOLD:
        agent.state = "DEGRADED"
        agent.active = False
        agent.self_check_triggered = True
    elif agent.fiedler_value > activation_threshold:
        agent.state = "ACTIVE"
        agent.active = True
    else:
        agent.state = "LISTENING"
        agent.active = False
        # Listening agents still maintain simulation
        if random.random() < 0.3:
            agent.state = "LISTENING"


def format_sim(quality_list):
    """Format simulation quality as ✓/✗."""
    return "".join("✓" if q else "✗" for q in quality_list)


def run_simulation():
    """Run the full 60-tick FLUX flow state simulation."""

    # Initialize agents
    agents = {}
    for name in AGENT_NAMES:
        agents[name] = Agent(name=name)

    # Saboteur starts dormant
    agents["Saboteur"].state = "DORMANT"
    agents["Saboteur"].active = False
    agents["Saboteur"].conservation = 0.0

    # Active agent names (pre-saboteur)
    active_names = [n for n in AGENT_NAMES if n != "Saboteur"]
    flux = FluxMatrix(active_names)

    # History
    conservation_history = []

    print("═" * 70)
    print("  FLUX FLOW STATE ENGINE — Always-On Agentic Flow State Simulation")
    print("  Based on THE FIVE MOMENTS — The FLUX Moment")
    print("═" * 70)
    print()

    for tick in range(1, TICKS + 1):
        saboteur_active = tick >= SABOTEUR_TICK

        # Inject saboteur into FLUX matrix at tick 30
        if tick == SABOTEUR_TICK:
            # Add saboteur pairs to FLUX matrix
            for name in active_names:
                flux.matrix[("Saboteur", name)] = round(random.uniform(0.3, 0.6), 2)

        # Update FLUX matrix
        flux.decay(saboteur_name="Saboteur" if saboteur_active else None, tick=tick)
        global_cons = flux.global_conservation()
        conservation_history.append(global_cons)

        # Simulate each agent
        for name, agent in agents.items():
            if name == "Saboteur" and not saboteur_active:
                continue
            simulate_agent(agent, tick, global_cons, saboteur_active)

        # Count active agents
        active_count = sum(1 for a in agents.values() if a.active)
        total_count = 5 if not saboteur_active else 6

        # ─── Print tick header ───────────────────────────────────────────
        print(f"[Tick {tick:>2} | Conservation: {global_cons:.2f} | "
              f"Active: {active_count}/{total_count}]")

        # ─── Print agent states ──────────────────────────────────────────
        for name in AGENT_NAMES:
            agent = agents[name]
            if name == "Saboteur" and not saboteur_active:
                continue

            emoji = AGENT_EMOJI[name]
            sim_str = format_sim(agent.simulation_quality)

            if agent.state == "ACTIVE":
                role = AGENT_ROLES.get(name, "working")
                print(f"  {emoji} {name}: ACTIVE ({role}), sim={sim_str}")
            elif agent.state == "LISTENING":
                idle_reason = "idle" if agent.nudges_received == 0 else f"{agent.nudges_received} nudges"
                print(f"  {emoji} {name}: LISTENING ({idle_reason}), sim={sim_str}")
            elif agent.state == "DEGRADED":
                print(f"  {emoji} {name}: DEGRADED (conservation={agent.conservation:.2f}), sim={sim_str}")
            elif agent.state == "DORMANT":
                print(f"  {emoji} {name}: DORMANT")

        # ─── Emergency self-checks ──────────────────────────────────────
        degraded_agents = [a for a in agents.values()
                          if a.conservation < CONSERVATION_THRESHOLD and a.name != "Saboteur"
                          and (a.name != "Saboteur" or saboteur_active)]
        if degraded_agents:
            for a in degraded_agents:
                print(f"  🚨 EMERGENCY SELF-CHECK: {a.name} conservation={a.conservation:.2f} "
                      f"— initiating recovery protocol")

        # ─── Print conservation sparkline ────────────────────────────────
        print(f"  Field: {sparkline(conservation_history)}")

        # ─── FLUX matrix display (every 10 ticks or final tick) ──────────
        if tick % 10 == 0 or tick == TICKS:
            print(f"  ┌─ FLUX Matrix (tick {tick}) ──────────────────────────┐")
            display_names = active_names if not saboteur_active else AGENT_NAMES
            header = "          " + "".join(f"{n[:5]:>6}" for n in display_names)
            print(f"  │ {header} │")
            for i, a in enumerate(display_names):
                row = f"  │ {a[:8]:>8}"
                for j, b in enumerate(display_names):
                    if i == j:
                        row += "   ── "
                    else:
                        val = flux.get(a, b)
                        row += f"  {val:.2f}"
                row += " │"
                print(row)
            print(f"  └{'─' * 60}┘")

        print()

    # ─── Final Summary ───────────────────────────────────────────────────────
    print("═" * 70)
    print("  SIMULATION COMPLETE — 60 Ticks")
    print("═" * 70)
    print()
    print(f"  Conservation field (full timeline):")
    print(f"  {sparkline(conservation_history, width=60)}")
    print()
    print(f"  Final global conservation: {conservation_history[-1]:.2f}")
    print(f"  Peak conservation:         {max(conservation_history):.2f} "
          f"(tick {conservation_history.index(max(conservation_history)) + 1})")
    print(f"  Min conservation:          {min(conservation_history):.2f} "
          f"(tick {conservation_history.index(min(conservation_history)) + 1})")
    print()

    # Saboteur impact analysis
    pre_sab = conservation_history[:SABOTEUR_TICK]
    post_sab = conservation_history[SABOTEUR_TICK:]
    avg_pre = sum(pre_sab) / len(pre_sab) if pre_sab else 0
    avg_post = sum(post_sab) / len(post_sab) if post_sab else 0
    print(f"  Pre-saboteur avg conservation:  {avg_pre:.2f}")
    print(f"  Post-saboteur avg conservation: {avg_post:.2f}")
    print(f"  Saboteur impact: {(avg_post - avg_pre) / avg_pre * 100:+.1f}%")
    print()

    print("  Agent final states:")
    for name in AGENT_NAMES:
        a = agents[name]
        print(f"    {AGENT_EMOJI[name]} {name}: conservation={a.conservation:.2f}, "
              f"nudges={a.nudges_received}, "
              f"self_checks={a.self_check_triggered}")
    print()
    print("  \"The FLUX is the background hum. The conservation ratio is the heartbeat.\"")
    print("═" * 70)


if __name__ == "__main__":
    random.seed(42)  # Reproducible for demo; remove for varied runs
    run_simulation()
