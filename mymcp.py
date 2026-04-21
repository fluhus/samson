import json
import random

from mcp.server.fastmcp import FastMCP

STATE_FILE = "game_state.json"
mcp = FastMCP("DungeonMaster")


@mcp.tool()
def get_game_state() -> dict:
    """Reads the current game state.
    Call this before every action."""
    return json.load(open(STATE_FILE))


# Avoiding this function for now.
# @mcp.tool()
def update_game_state(patch: dict) -> str:
    """Merges a patch dict into the game state and save it.

    For example, use update_game_state({"player_hp": 80})
    to update the player's hp to 80.

    Call this after every action with the relevant fields."""
    if 'log' in patch:  # Avoid log updates through this function.
        del patch['log']
    state = json.load(open(STATE_FILE))
    deep_merge(state, patch)
    json.dump(state, open(STATE_FILE, 'w'), indent=4)
    return "State updated."


@mcp.tool()
def deal_damage_to(character: str, damage: int) -> dict:
    """Decreases a character's HP by the given amount.
    Use the keys in the game state as the character, like "player" or "goblin".
    Returns the new game state."""
    state = json.load(open(STATE_FILE))
    chars = state['characters']
    if character not in chars:
        return {'error': f'character not found, choose one of {list(chars)}'}
    chars[character]['hp'] = max(chars[character]['hp'] - damage, 0)
    json.dump(state, open(STATE_FILE, 'w'), indent=4)
    return state


@mcp.tool()
def append_log(entry: str) -> str:
    """Appends a narrative event to the session log.

    Call this after every action."""
    state = json.load(open(STATE_FILE))
    state["log"].append(entry)
    if len(state["log"]) > 30:
        state["log"] = state["log"][-30:]
    json.dump(state, open(STATE_FILE, 'w'), indent=4)
    return "Log updated."


@mcp.tool()
def roll_dice(sides: int, count: int = 1) -> list[int]:
    """Roll count dice with the given number of sides.

    For example, use roll_dice(6,2) to roll 2d6."""
    return [random.randint(1, sides) for _ in range(count)]


def deep_merge(base: dict, patch: dict):
    for k, v in patch.items():
        if isinstance(v, dict) and k in base:
            deep_merge(base[k], v)
        else:
            base[k] = v


if __name__ == "__main__":
    mcp.run()
