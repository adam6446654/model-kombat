"""Local stand-in for the organisers' buttons.py (same interface) so the agent
can be tested without the emulator. Not part of the submission."""
_KEYS = (('up', 'Up'), ('down', 'Down'), ('right', 'Right'), ('left', 'Left'),
         ('select', 'Select'), ('start', 'Start'), ('Y', 'Y'), ('B', 'B'),
         ('X', 'X'), ('A', 'A'), ('L', 'L'), ('R', 'R'))


class Buttons(object):

    def __init__(self, buttons_dict=None):
        if buttons_dict is not None:
            self.dict_to_object(buttons_dict)
        else:
            self.init_buttons()

    def init_buttons(self):
        for attr, _ in _KEYS:
            setattr(self, attr, False)

    def dict_to_object(self, buttons_dict):
        for attr, key in _KEYS:
            setattr(self, attr, buttons_dict[key])

    def object_to_dict(self):
        return dict((key, getattr(self, attr)) for attr, key in _KEYS)
