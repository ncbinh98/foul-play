"""nexus: inference must not crash when our own selection is unknown (advice mode, missed turn)."""
from fp import constants
from fp.battle.protocol import process_battle_updates
from fp.battle.state import Battle, LastUsedMove, Pokemon
from fp.modes.standard_battle import StandardBattleMode


def _battle():
    b = Battle(None)
    b.generation = "gen7"
    b.mode = StandardBattleMode()
    b.user.name = "p1"
    b.opponent.name = "p2"
    b.user.active = Pokemon("ferrothorn", 100)
    b.opponent.active = Pokemon("greninja", 100)
    return b


def test_unknown_last_selected_move_does_not_crash_speed_or_scarf_checks():
    b = _battle()
    b.user.last_selected_move = LastUsedMove("", "", 0)
    b.msg_list = ["|move|p2a: Greninja|Ice Beam|p1a: Ferrothorn", "|-damage|p1a: Ferrothorn|200/352", "|upkeep", "|turn|3"]
    process_battle_updates(b)  # used to raise KeyError: ''
    assert b.opponent.active.name == "greninja"


def test_switch_selection_does_not_crash():
    b = _battle()
    b.user.last_selected_move = LastUsedMove("ferrothorn", "switch ferrothorn", 2)
    b.msg_list = ["|move|p2a: Greninja|Ice Beam|p1a: Ferrothorn", "|-damage|p1a: Ferrothorn|200/352", "|upkeep", "|turn|3"]
    process_battle_updates(b)
    assert constants.UNKNOWN_ITEM == b.opponent.active.item or b.opponent.active.item
