# PrintBuddy Arcade V4 — design before implementation

## Scope and users
The former MNIT Jaipur student-run startup is permanently closed. The public website is a free archive and casual entertainment hub for students, visitors and friends, not a reopened print business. Retain original visual identity, all eight existing games and all original poster records. Add ten independent casual games, not ten skins of a single game.

## Platform design
Static HTML/CSS/ES modules/Canvas 2D; no backend, account, tracking, or payments required. A single accessible player shell owns input, pause, restart, fullscreen, score storage, timing and viewport. Each new game has its own state, rules, update and renderer; fixed 1/120 s steps with capped elapsed time; draw via requestAnimationFrame; normalized pointer coordinates; keyboard and touch actions; visibility pause. No remote libraries in the new games. Use versioned service-worker caching only for public game assets, never contact/admin. Save only integer best scores, not personal data. Future games can add registry entries and independent modules; split bundles by genre once size warrants it. A larger production catalog should use build-time manifests, lazy loading, route-specific assets, browser/device matrices, performance budgets, accessibility, replayable seeds, deterministic simulation tests and per-game telemetry only with consent.

## Game designs (ten additional)
| Game | Audience / purpose | Core loop and mathematical model | Desktop / mobile | Success / fail |
|---|---|---|---|---|
| Air Hockey | Quick reflex | Paddle impulse, puck restitution and opposing AI | Pointer drag or arrows / drag or arrows | First to 7 |
| Brick Breaker | Precision | Circle/rectangle collisions, paddle steering, brick grid | Pointer or arrows / drag | Clear bricks / miss ball |
| Meteor Dodge | Reflex | Velocity integration, spawn pacing, circle overlap | WASD/arrows / drag | Survival score / three hits |
| Gravity Golf | Aim | Drag vector launch, gravity, ground bounce, cup capture | Drag / drag | Sink in few shots |
| Pendulum Hook | Timing | Angular acceleration, rope constraint, ballistic release | Space / action | Cross finish / fall |
| Maze Escape | Logic | Seeded depth-first maze, grid adjacency, shortest-route objective | Arrows / D-pad | Reach exit |
| Memory Match | Concentration | Pair permutation, matching state, move counts | Click or keyboard cursor / tap | Find all pairs |
| Number Sprint | Mental math | Arithmetic expression, timed multiple choice | 1–4 / tap | 60 seconds score |
| Tower Stack | Spatial timing | Moving block, interval intersection, accumulated height | Space / tap | Stack until miss |
| Wave Rider | Coordination | Sinusoidal terrain, acceleration, gravity and landing tolerance | Arrows / D-pad | Distance / crash |

## Quality gates
Each new mode must launch, draw, accept inputs, pause, restart, persist scores without errors; browser smoke in desktop/mobile dimensions, offline reload. Add deterministic tests for pure math, gameplay boundary cases and scoring before claiming full release readiness. Fullscreen support is browser-dependent. 2D/pseudo-3D prototypes are not AAA simulations. Existing eight games receive regression checks; future deep game-by-game test matrix is not equivalent to launch smoke.

## Gallery
Preserve original dark photo-based Wall of Buddy. Search/filter archive, responsive portrait cards, lazy thumbnails, inspect detail. Add open-access museum search with author/source/license and original-size image links only for records positively marked public domain. Third-party archives are reference only; no unlicensed downloads. Link out to original official sources for copyrighted works. No promise that all internet images can be copied. Reference: https://api.artic.edu/docs/ and https://www.metmuseum.org/hubs/open-access.

## Contact
Static contact form drafts a message locally to the previously published WhatsApp contact; users explicitly open/send it themselves. No network submission, storage, print orders or promise of a reply. Verify recipient still valid before release; show fallback copy. Do not ask for sensitive data.

## Release
Keep changes on PR; validate generated artifact, original site routes, desktop and mobile smoke, offline cache, then review. Reference browsing: https://poki.com/en/mobile (mobile discovery patterns), not copied source/assets.
