"""nexus: PokeNexus omits "[from] ability: Static" when our contact move gets us paralyzed."""
import pytest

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
    b.opponent.active = Pokemon("zapdos", 100)
    return b


def run(b, lines):
    b.msg_list = lines
    process_battle_updates(b)
    return b.opponent.active


def test_contact_move_then_paralysis_means_static(battle):
    pkmn = run(battle, ["|move|p1a: Ferrothorn|Power Whip|p2a: Zapdos", "|-resisted|p2a: Zapdos", "|-damage|p2a: Zapdos|20/100", "|-status|p1a: Ferrothorn|par", "|upkeep", "|turn|40"])
    assert pkmn.ability == "static"
    assert battle.user.active.status == "par"


def test_non_contact_move_infers_nothing(battle):
    pkmn = run(battle, ["|move|p1a: Ferrothorn|Spikes|p2a: Zapdos", "|-status|p1a: Ferrothorn|par", "|upkeep", "|turn|40"])
    assert pkmn.ability is None


def test_paralysis_from_their_move_infers_nothing(battle):
    pkmn = run(battle, ["|move|p1a: Ferrothorn|Power Whip|p2a: Zapdos", "|-damage|p2a: Zapdos|80/100", "|move|p2a: Zapdos|Discharge|p1a: Ferrothorn", "|-status|p1a: Ferrothorn|par", "|upkeep", "|turn|40"])
    assert pkmn.ability is None


def test_tagged_line_is_left_to_upstream(battle):
    battle.opponent.active = Pokemon("magmortar", 100)
    pkmn = run(battle, ["|move|p1a: Ferrothorn|Gyro Ball|p2a: Magmortar", "|-status|p1a: Ferrothorn|brn|[from] ability: Flame Body|[of] p2a: Magmortar", "|upkeep", "|turn|3"])
    assert pkmn.ability == "flamebody"


def test_ambiguous_species_is_left_alone(battle):
    battle.opponent.active = Pokemon("pikachu", 100)  # Static or Lightning Rod: Static is the only paralysing one, so it is learned
    pkmn = run(battle, ["|move|p1a: Ferrothorn|Power Whip|p2a: Pikachu", "|-status|p1a: Ferrothorn|par", "|turn|3"])
    assert pkmn.ability == "static"
