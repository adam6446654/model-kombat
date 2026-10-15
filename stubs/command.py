"""Local stand-in for the organisers' command.py. Not part of the submission."""
from buttons import Buttons


class Command(object):

    def __init__(self):
        self.player_buttons = Buttons()
        self.player2_buttons = Buttons()
        self.type = "buttons"
        self.save_game_path = ""

    def object_to_dict(self):
        return {'p1': self.player_buttons.object_to_dict(),
                'p2': self.player2_buttons.object_to_dict(),
                'type': self.type, 'player_count': 2,
                'savegamepath': self.save_game_path}
