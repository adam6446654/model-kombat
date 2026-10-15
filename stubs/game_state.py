"""Local stand-ins for the organisers' game_state.py / player.py. Not part of
the submission."""
from buttons import Buttons


class Player(object):

    def __init__(self, d):
        self.player_id = d['character']
        self.health = d['health']
        self.x_coord = d['x']
        self.y_coord = d['y']
        self.is_jumping = d['jumping']
        self.is_crouching = d['crouching']
        self.player_buttons = Buttons(d['buttons'])
        self.is_player_in_move = d['in_move']
        self.move_id = d['move']


class GameState(object):

    def __init__(self, d):
        self.player1 = Player(d['p1'])
        self.player2 = Player(d['p2'])
        self.timer = d['timer']
        self.fight_result = d['result']
        self.has_round_started = d['round_started']
        self.is_round_over = d['round_over']
