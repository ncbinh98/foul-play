"""nexus: Magic Guard inferred from residual damage that did not happen (gen 7 has no Heavy-Duty Boots)."""
import pytest

from fp import constants
from fp.battle.protocol import process_battle_updates
from fp.battle.state import Battle, Pokemon
from fp.modes.standard_battle import StandardBattleMode


@pytest.fixture
def battle():
    b = Battle(None)
    b.generation = "gen7"
    b.mode = StandardBattleMode()
    b.user.name = "p1"
    b.opponent.name = "p2"
    b.user.active = Pokemon("ferrothorn", 100)
    b.opponent.active = Pokemon("heatran", 100)
    b.opponent.reserve = [Pokemon("clefable", 100)]
    b.opponent.side_conditions[constants.STEALTH_ROCK] = 1
    return b


def run(b, lines):
    b.msg_list = lines
    process_battle_updates(b)
    return b.opponent.active


def test_switch_into_stealth_rock_without_damage_means_magicguard(battle):
    pkmn = run(battle, ["|switch|p2a: Clefable|Clefable, L100, F|100/100", "|turn|5"])
    assert pkmn.name == "clefable"
    assert pkmn.ability == "magicguard"


def test_stealth_rock_damage_rules_out_magicguard(battle):
    pkmn = run(battle, ["|switch|p2a: Clefable|Clefable, L100, F|100/100", "|-damage|p2a: Clefable|88/100|[from] Stealth Rock", "|turn|5"])
    assert pkmn.ability is None
    assert "magicguard" in pkmn.impossible_abilities


def test_pokenexus_lowercase_source_is_understood(battle):
    pkmn = run(battle, ["|switch|p2a: Clefable|Clefable, L100, F|100/100", "|-damage|p2a: Clefable|88/100|[from] stealthrock", "|turn|5"])
    assert "magicguard" in pkmn.impossible_abilities


def test_species_without_magicguard_is_left_alone(battle):
    battle.opponent.reserve = [Pokemon("scizor", 100)]
    pkmn = run(battle, ["|switch|p2a: Scizor|Scizor, L100, M|100/100", "|turn|5"])
    assert pkmn.ability is None
    assert "magicguard" not in pkmn.impossible_abilities


def test_burn_without_damage_at_upkeep_means_magicguard(battle):
    battle.opponent.side_conditions[constants.STEALTH_ROCK] = 0
    battle.opponent.active = Pokemon("clefable", 100)
    pkmn = run(battle, ["|move|p1a: Ferrothorn|Will-O-Wisp|p2a: Clefable", "|-status|p2a: Clefable|brn", "|upkeep", "|turn|6"])
    assert pkmn.ability == "magicguard"


def test_burn_damage_at_upkeep_rules_out_magicguard(battle):
    battle.opponent.side_conditions[constants.STEALTH_ROCK] = 0
    battle.opponent.active = Pokemon("clefable", 100)
    pkmn = run(battle, ["|move|p1a: Ferrothorn|Will-O-Wisp|p2a: Clefable", "|-status|p2a: Clefable|brn", "|-damage|p2a: Clefable|94/100 brn|[from] brn", "|upkeep", "|turn|6"])
    assert "magicguard" in pkmn.impossible_abilities
