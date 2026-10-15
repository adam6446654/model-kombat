"""The policy's action space: what the network chooses between.

One-frame actions are re-chosen every frame. Macro actions are short input
sequences (a special move needs several directions and a button over a few
frames); once chosen they play out, and the network chooses again when the
move is finished. Both kinds are standard action-space design for fighting
game agents; neither decides anything by itself."""
from .scripts import SCRIPTS

ACTIONS = (
    'neutral',      # no input
    'walk_fwd',     # hold forward
    'block_hi',     # hold back: walks back, blocks standing
    'block_lo',     # hold down-back: blocks crouching
    'hadouken',     # fireball (heavy)
    'dp',           # dragon punch (medium)
    'sweep',        # crouching heavy kick
    'crmk_fb',      # crouching medium kick, cancelled into a fireball
    'throw',        # forward + heavy punch
    'jump_in',      # forward jump with a late heavy kick
    'land_combo',   # crouching medium kick into fireball, timed for landing
    'mash',         # shake the stick and press everything (escapes holds)
    # added for reinforcement learning to explore; absent from demonstrations
    'jump_up',      # neutral jump (over a fireball, in place)
    'jump_back',    # backward jump
    'hadouken_lp',  # slow fireball
    'tatsu',        # hurricane kick (travels forward, airborne)
)
NA = len(ACTIONS)
INDEX = dict((a, i) for i, a in enumerate(ACTIONS))

ONE_FRAME = {
    'neutral': (),
    'walk_fwd': ('F',),
    'block_hi': ('B',),
    'block_lo': ('D', 'B'),
}
MASH = (('F', 'LP', 'MP', 'HP', 'LK', 'MK', 'HK'), ('B',))
MACROS = frozenset(a for a in ACTIONS if a in SCRIPTS and a not in ONE_FRAME)

# how a recorded demonstration maps onto these actions
FROM_DEMO = {
    'walk_fwd': 'walk_fwd', 'walk_back': 'block_hi', 'guard': 'block_lo',
    'block_hi': 'block_hi', 'block_lo': 'block_lo', 'stand': 'neutral',
    'hadouken': 'hadouken', 'dp': 'dp', 'sweep': 'sweep', 'crmk_fb': 'crmk_fb',
    'throw': 'throw', 'jump_in': 'jump_in', 'land_combo': 'land_combo',
}
