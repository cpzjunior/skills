# Games built with this skill

Optional references. If one is close to the new game, read only that one, starting with
its `README.ai.md`; open chapters and source files only as needed.

- [Air Hockey Pro: The Path to Glory](https://github.com/cpzjunior/air-hockey-pro): top-down air hockey with a career mode.
  Closest for free 2D movement and fast collisions.
- [Crappy Bird: Poop Bombing](https://github.com/cpzjunior/crappy-bird): endless side-scrolling flight with bombs, a career and a shop.
  Closest for gravity, scrolling and generated courses.
- [Dice Conquest: The High Roller’s War](https://github.com/cpzjunior/dice-conquest): turn-based territory conquest resolved with dice sums.
  Closest for hex maps, procedural campaigns, exact probabilities and turn-based AI.
- [Elemental Bombs: Chain Reactions](https://github.com/cpzjunior/elemental-bombs): grid action and puzzle game where
  elemental explosions mix and trigger chain reactions.
  Closest for grid movement, destructible arenas, blast planning and enemy behavior.
- [Extreme Ironing Championship: Flat Out Peril](https://github.com/cpzjunior/extreme-ironing-championship):
  side-view platforming, board setup and ironing in a five-discipline championship.
  Closest for variable jumps, hazards, inverted-pendulum and grid minigames.
- [Galactic Border Control: Human Quarantine](https://github.com/cpzjunior/galactic-border-control): satirical
  inspection and management where a rulebook decides every stamp.
  Closest for shift state machines, procedural cases, incidents and progressive rules.
- [Infinite Backrooms Manager: Entity-Proof Audit](https://github.com/cpzjunior/infinite-backrooms-manager):
  top-down management in endless procedurally computed corridors.
  Closest for infinite worlds, inventory, orders, entity AI and audit goals.
- [Minezone Pathfinder: Creating the Safe Route](https://github.com/cpzjunior/minezone-pathfinder): minefield puzzle where a limited scanner
  reveals a safe route across dangerous terrain.
  Closest for logic puzzles, route planning, generated maps and solver validation.
- [Paddle Grand Master: The World Circuit](https://github.com/cpzjunior/paddle-grand-master): Pong-like paddle game with tournaments.
  Closest for paddles, ball bounces and trajectory prediction.
- [Parasite Shooter: Microscopic Menace](https://github.com/cpzjunior/parasite-shooter): microscopic top-down shooter with campaigns,
  survival waves, bosses and upgrades.
  Closest for top-down shooting, enemy behavior, boss phases and generated maps.
- [Seiji-Man: Public Money Dash](https://github.com/cpzjunior/seiji-man): maze chase where a politician collects coins while chasers hunt him.
  Closest for text-map mazes on a cell grid, corridor movement and chasers with personalities
  that path with breadth-first search.
- [Shared Stack Duel: One Board, Two Rivals](https://github.com/cpzjunior/shared-stack-duel): turn-based falling-block duel
  where two rivals alternate on one shared board.
  Closest for shared-board rules, alternating turns, falling pieces and a placement-search bot.
- [Slinky Escape: No Cage Can Hold My Hunger](https://github.com/cpzjunior/slinky-escape): top-down snake escaping through the house and the city.
  Closest for step movement with a turn queue, A* chasers, stars for par times and darkness
  with light cones.
- [The Counterspy: Infiltrate, Disguise, Discover](https://github.com/cpzjunior/the-counterspy): side-view stealth with disguises,
  suspicion, guards and a lockdown escape.
  Closest for building navigation, guard state machines, witness detection and stealth rules.
- [To the Moon and Beyond: One Leap For My Cheese](https://github.com/cpzjunior/to-the-moon-and-beyond): vertical
  platformer with automatic meteor bounces and timed Super Bounces.
  Closest for pogo physics, timed inputs, reachability checks and endless climbing.
- [Trebucket Siege: Ballistic Warfare in Motion](https://github.com/cpzjunior/trebucket-siege): real-time side-view siege
  with mobile trebuchets, projectiles and destructible structures.
  Closest for projectile physics, wind, structural support and collapse.
- [Varzea Soccer: Inglourious Ballers](https://github.com/cpzjunior/varzea-soccer): single-player slapstick
  arcade football with quick matches, championships, careers and chaos interruptions.
  Closest for soccer match rules, team editing, progression and randomized match events.

When a game serves as the base, copy its generic files (menus, saves, localization, scene
manager, audio renderer, build files) with shell commands and replace the
namespace; do not retype them or create a shared library, so each repository reads on its
own. Then search for leftovers of the old game's name.

Reusing a base game is optional. Without a local clone (no git access, or the GitHub API is
refused), read a reference's `README.ai.md` and files only for consultation, through raw URLs
such as `https://raw.githubusercontent.com/cpzjunior/slinky-escape/HEAD/README.ai.md`, and write the generic files from this skill and its references instead.
