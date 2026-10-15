# Rule compliance

**The agent is a machine-learning model.** Every in-match decision is made by a
neural network (`mk/net.py`, a multilayer perceptron; weights in
`mk/policy_weights.py`) that maps the current game-state features to one of
12 actions. There is no hand-written decision logic in the submission.

**Entry point:** `bot.py`. Initialisation is `Bot()`; inference is
`fight(game_state, player)`.

**What is submitted, and what each part does**

| Part | Role | Decides anything? |
|---|---|---|
| `mk/adapter.py` | reads and validates the documented game-state fields | no |
| `mk/tracker.py` | state estimation: filters positions, tracks projectiles, keeps running statistics of the current match | no |
| `mk/features.py` | turns that state into the 50 numbers the network reads | no |
| `mk/net.py`, `mk/policy_weights.py` | the trained policy network: picks the action | **yes (learned)** |
| `mk/actions.py`, `mk/scripts.py` | the action set; special moves are short input sequences (macro actions) that play out once chosen | no |
| `mk/learned.py` | runs the loop: update state, ask the network, play the action | no |

**How it was trained** (`tools/train_policy.py`, offline, not part of the
submission): behaviour cloning from recorded demonstrations on the real game,
then DAgger (the learner plays, a demonstrator labels the situations it
reaches), with reinforcement learning fine-tuning where time allowed. The
demonstrator and all training tools live outside the submission (`teacher/`,
`rig/`, `tools/`).

**Dependencies:** Python standard library only at match time (`gc`, `time`,
`random`, `math`). Training uses numpy.

**Game-state fields read** (all in `mk/adapter.py`, nowhere else):
`player1`, `player2` -> `player_id`, `health`, `x_coord`, `y_coord`, `is_jumping`,
`is_crouching`, `player_buttons`, `is_player_in_move`, `move_id`; and `timer`,
`has_round_started`, `is_round_over`. Each value is type-checked and range-clamped.

**Output:** controller buttons on the provided `Command` object. Nothing else.

**Not used anywhere in the submission:** network, file I/O, emulator memory,
subprocesses, dynamic code execution. `python tools/check_compliance.py` scans for these.

**No opponent-specific behaviour:** the features describe the current match only
(positions, motion, health, timers, how this opponent has behaved so far). There
are no names, identifiers, character-specific or team-specific branches, and no
stored data about any entrant.

**Stability:** every call to `fight()` is wrapped; any internal error returns a
crouch-block command. Decision time is measured per call into a fixed buffer.
