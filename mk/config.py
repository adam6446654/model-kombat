"""Every tunable lives here. Values marked CAL are guesses until measured on the
official ROM with tools/calibrate_bot.py."""

SEED = 1234
DISABLE_GC = True
DEV_LOG = False          # True only in dev harnesses; match code never logs

# --- world (from the 2025 FAST project's logged data) ---
GROUND_Y = 192           # y grows downward; jump apex ~142
AIR_EPS = 4
HEALTH_MAX = 176
HEALTH_DEAD_MIN = 200    # raw health above this is an underflow (dead), not a big number
X_LO, X_HI = 0, 600
Y_LO, Y_HI = 0, 260
MAX_V = 12               # a body cannot move further than this in one frame
VICTIM_TOL = 16          # measured: attack frames show the victim's x within 3-13 px of its body
X_OK_LO, X_OK_HI = 40, 480   # body positions outside the stage (walls 55 / 457) are load-time junk
LIMB_MAX = 60            # an attack object further than this from its owner is a projectile
ADOPT_FRAMES = 3         # unexplained raw positions are believed once they hold this long
CORNER_L, CORNER_R = 67, 445   # measured walls are at 55 and 457

# --- SNES default pad: Y/X/L = light/medium/heavy punch, B/A/R = kicks ---
BTN = {'LP': 'Y', 'MP': 'X', 'HP': 'L', 'LK': 'B', 'MK': 'A', 'HK': 'R'}

# --- input scripts ---
HOLD = 1                 # measured: one frame per direction works 6/6 (re-check on the official build)
DP_BTN = 'MP'
FB_BTN = 'HP'
TACTIC_HOLD = 8          # frames a walk/guard choice lasts before re-deciding
DP_GUARD = 3             # measured: forward held within 2 frames turns a fireball into a dragon punch
JUMP_ATK_DELAY = 25      # measured: kick 28 frames after pressing up hits standing and crouching
RECOVERY_CAP = 60        # stop trusting my own in_move flag this long after a script
STAGGER = 10             # frames of crouch-block after taking a hit

# --- ranges in pixels (CAL) ---
THROW_RANGE = 38         # measured: throws connect up to 40
POKE_RANGE = 64          # measured: crouching medium kick and sweep reach 66
SWEEP_RANGE = 64         # measured: 66
KEEPOUT_SPEED = 1.0      # opponent walking at me faster than this (px/frame) is not blocking
DP_RANGE = 45            # measured: a dragon punch hits a grounded opponent twice inside this (54 once)
FB_MIN_DIST = 80
JUMP_IN_MIN, JUMP_IN_MAX = 92, 120   # measured: jump-in kick + low kick + fireball works from 94-121
FAR_DIST = 150
AA_RANGE = 85
JUMP_AIR = 34            # measured: frames a jump spends off the ground
AA_INSTANT_DIST = 90     # measured: inside this, answer a jump at once; outside, from air-frame 6
AA_KICK_REACH = 62       # measured: a jump kick already out can reach me from inside this
AA_TOO_CLOSE = 25        # a jump from point-blank cannot be beaten on reaction: block
AA_LATEST = 19           # measured: a dragon punch started by this air-frame of their jump wins
AA_LEFT_MIN = 13         # ... i.e. at least this many frames before they land (Ryu: 34 - 21)
JUMP_REACH = 78          # measured: Ryu's forward jump; other characters are learned in-match
AA_CROSS_LATEST = 10     # measured: if they will cross over me, only this early
AA_LAND_MAX = 55         # measured: jumps landing further than this from me do not reach
FB_SAFE_DIST = 135       # measured: closer than ~125, a jump over my fireball hits me
JUMPY = 0.25             # one jump keeps an opponent counted as a jumper for ~8 seconds
AA_MIN_HEIGHT = 22       # a real jump is this high within 3 frames; a knockdown bounce is not
THREAT_RANGE = 100

# --- projectile model (CAL) ---
FB_STARTUP = 10          # measured: press to projectile on screen
FB_SPAWN_OFF = 36        # measured
FB_SPEED = 3.8           # measured: heavy fireball px/frame (light is 2.1)
FB_LIFE = 140
FB_LOST = 10             # an observed projectile not seen for this long is gone
FB_ASSUME_DIST = 120     # no button data: a far in_move is assumed to be a projectile
BLOCK_TTI = 12           # start blocking this many frames before predicted impact

# --- defence / punish (CAL) ---
PUNISH_AGE = 14          # opponent's move is assumed to be in recovery after this
ATTACK_MAX_AGE = 40

# --- clock / stall ---
TURTLE_TIME = 15
STALL_FRAMES = 300
STALL_BONUS = 0.6

# --- bandit ---
ALPHA = 0.3
TEMP = 0.5
REWARD_SCALE = 20.0
