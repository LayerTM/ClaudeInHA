# Changelog

## Unreleased

### Changed
- Base image debian-base 9.6.0 -> 9.7.0: stopping the add-on waits less, the service supervisor no longer logs each start and stop step (warnings and errors still show), and Debian's current updates are included ([release notes](https://github.com/hassio-addons/app-debian-base/releases/tag/v9.7.0)).
- hass-mcp 0.12.1 -> 0.12.3: `homeassistant.toggle` is refused for a cover named under `target`, `toggle`/`turn_on`/`turn_off` refuse target data they cannot honour, and more kinds of secrets are redacted ([releases](https://github.com/voska/hass-mcp/releases)).

## [1.66.2] — 2026-12-31

### Security
- Typed secrets (tokens, passwords, API keys, alarm and lock codes) in a command or in a tool's arguments are now masked in the audit log (`ha-audit`), which only the add-on's own user can read. A secret passed without a name that marks it is not recognised.

### Fixed
- A safety backup that fails no longer counts as made: the next risky change tries again, and Claude is told that there is no new restore point and why.
- Service calls made through any Home Assistant address, or with `hass-cli`, are now recorded in the audit log.

### Changed
- hass-mcp 0.8.2 -> 0.12.1 ([releases](https://github.com/voska/hass-mcp/releases)), same tools: toggling a cover is now refused (open or close it instead); entity and automation listings and summaries no longer stop silently at 100 entries; times with a UTC offset are converted correctly; Home Assistant errors are reported instead of empty lists; a list or search `limit` of zero or less is now refused; the error log's integration filter also finds the integration's submodules and custom integrations.
- The console font (`@fontsource/jetbrains-mono` 6.0.2) adds the Vietnamese letters; `Ă` is now drawn with the browser's fallback font. `iconv-lite` 0.7.4 and `get-intrinsic` 1.3.2.
- Debian packages from the 2026-12-31 snapshot.

## [1.66.0] — 2026-12-24

### Security
- `ws` 8.23.4 (was 8.23.3, [release notes](https://github.com/websockets/ws/releases/tag/8.23.4)), used by the console's terminal socket and by the prompt server's connections to Home Assistant, fixes two denial-of-service flaws a connected peer could trigger: [GHSA-8862-65x6-997w](https://github.com/websockets/ws/security/advisories/GHSA-8862-65x6-997w) (compressed messages; it applies to the Home Assistant connections only) and [GHSA-25qv-j4h4-x525](https://github.com/websockets/ws/security/advisories/GHSA-25qv-j4h4-x525) (a frame sent in very many tiny pieces).

### Added
- A `read` of `POST /api/prompt` can list the cameras Claude may look at (`cameras`, each with its name and area). Claude then decides, in any language, whether the question needs a picture; it can take at most three in a request, only from the listed cameras, and each look is recorded. Sending one camera as `image_entity` works as before.

### Fixed
- A camera that answers with an animated picture no longer leaves its frames behind in the work folder; the first frame is read, scaled down like any other picture.
- The health check and the morning briefing now ask Claude with no tools and no MCP servers. Until now this background question, which includes names from your home, could use Claude Code's built-in tools that need no approval, anything your settings already allow, and your MCP servers.
- When the account limits cannot be read, the reason (the HTTP status, or what was wrong with the answer, never its content) is now passed to the add-on log instead of being dropped.

### Changed
- Claude Code CLI 2.1.351 -> 2.1.352 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
- Playwright MCP 0.0.87 -> 0.0.88: fixes for isolated contexts after a tab crash, the file access check for dangling symlinks and request history, which now keeps at most 1,000 requests per tab. No tools added or removed ([release notes](https://github.com/microsoft/playwright-mcp/releases/tag/v0.0.88)).
- Claude Code CLI 2.1.352 -> 2.1.353: fixes, among them for `claude -p` returning an empty result after a switch to a fallback model and for made-up tool calls when all tools are turned off; skills from MCP servers are now generally available ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
- Home Assistant CLI 6.1.1 -> 6.2.0: `sae` is offered for `ha network update` Wi-Fi authentication, and backup freeze and thaw use the container operation timeout ([release notes](https://github.com/home-assistant/cli/releases/tag/6.2.0)).
- hass-mcp 0.6.3 -> 0.6.4: an entity search that ends in a device kind ("porch light") and finds nothing is retried without that word, in that domain. No tools added or removed; its Python dependencies are updated with it ([release notes](https://github.com/voska/hass-mcp/releases/tag/v0.6.4)).
- Claude Code CLI 2.1.353 -> 2.1.358. From 2.1.354 the default Opus and Sonnet models move to version 5.6 on most plans, and they start at medium effort; a `model` you set in the options is kept ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
- hass-mcp 0.6.4 -> 0.8.2 adds five tools for the console that only read: `list_automation_traces`, `get_automation_trace`, `get_automation_config`, `get_script_config` and `render_template`. With an administrator's `ha_token` Claude can now read your automations and scripts, their recent runs and the result of a template. Configurations and traces have passwords, tokens and webhook IDs masked unless Claude asks for the raw values. Chats from Assist and automations do not get these tools. Should the `ha_token` itself turn up in a hass-mcp result or error, it is now shown as `***` (dashboard configurations are returned as stored), and a WebSocket request that Home Assistant does not answer gives up after 30 seconds ([changelog](https://github.com/voska/hass-mcp/blob/master/CHANGELOG.md)).
- Debian packages come from the 2026-12-24 snapshot (was 2026-12-17).
- ha-agent-core 0.17.3 -> 0.18.0: the camera list and the fixes above, and `playwright-core` 1.66.1 for the dashboard screenshot helper ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.18.0)).

## [1.65.2] — 2026-12-17

### Changed
- Node.js 26.15.0 -> 26.15.1, a maintenance release of the 26 LTS line; its notes list commits only, with no notable-changes or security section ([release notes](https://github.com/nodejs/node/blob/main/doc/changelogs/CHANGELOG_V26.md#26.15.1)).
- ha-agent-core 0.17.2 -> 0.17.3: `ws` 8.23.3 for the console's terminal socket (protocol conformance fixes in the opening handshake and extension negotiation; no security advisory) and `playwright-core` 1.66.0 for the dashboard screenshot helper, whose calls the release's breaking changes do not touch ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.17.3)).

## [1.65.1] — 2026-12-17

### Changed
- Claude Code CLI 2.1.341 -> 2.1.351 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
- Playwright MCP 0.0.86 -> 0.0.87: replies to page actions name each page snapshot and list what changed since the previous one, and an action that opens a dialog returns at once instead of waiting for its timeout. The browser tools offered are unchanged ([release notes](https://github.com/microsoft/playwright-mcp/releases/tag/v0.0.87)).
- yq 4.54.3 -> 4.55.1: adds the jq-style `startswith` and `endswith` operators; no change to existing behaviour ([release notes](https://github.com/mikefarah/yq/releases/tag/v4.55.1)).
- Debian packages come from the 2026-12-17 snapshot (was 2026-12-10).

## [1.65.0] — 2026-12-10

### Added
- `core_certificate_check` option: `warn` (default) or `enforce`. `warn` keeps today's behaviour: a Home Assistant HTTPS certificate the app cannot verify is reported and the connection is still made (a certificate it cannot judge at all is refused in either mode). `enforce` refuses the connection unless the certificate is the one named by `core_certificate_sha256` (when set, the only one accepted), or, with no pin, a certificate under `/ssl` or one with a trusted public chain naming the same DNS names and IP addresses as a certificate under `/ssl`. A refused read ends with the new reason `core-certificate-refused` (chat health `last_reason` and the audit line), and a Home Assistant notification says how to trust the certificate. The default is not changed by an update. See [Troubleshooting](DOCS.md#troubleshooting).

### Changed
- With `warn`, the log and the notification for an unverified certificate no longer say a later version may refuse it. A certificate under `/ssl` may also be a single DER file.
- Claude Code CLI 2.1.335 -> 2.1.341 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
- Debian packages come from the 2026-12-10 snapshot (was 2026-12-02).
- `hass-cli` (homeassistant-cli) 1.0.0 -> 1.0.1: `--insecure` now applies to every request ([release notes](https://github.com/home-assistant-ecosystem/home-assistant-cli/releases/tag/1.0.1)).
- Home Assistant MCP server (hass-mcp) 0.6.2 -> 0.6.3: a failed `call_service` now reports `success: false` with Home Assistant's error message.

### Fixed
- A confirmed write that turns one entity on or off and then acts on the same entity again no longer sends the later action before the earlier one has taken effect: it waits, for at most 10 seconds, until Home Assistant shows the state the earlier action sets. An effect that does not show in time fails the earlier action with `not observed:`.

### Security
- Node.js 26.14.0 -> 26.15.0, a security release with fixes in HTTP/2, TLS, crypto, `fs` and `net` ([release notes](https://github.com/nodejs/node/blob/main/doc/changelogs/CHANGELOG_V26.md#26.15.0)).
- The console's terminal socket uses `ws` 8.23.2 (was 8.23.1), which fixes two high-severity denial-of-service flaws ([GHSA-rx28-c24h-x234](https://github.com/websockets/ws/security/advisories/GHSA-rx28-c24h-x234), [GHSA-w7p6-25gg-jppr](https://github.com/websockets/ws/security/advisories/GHSA-w7p6-25gg-jppr)).

Built on ha-agent-core 0.17.2 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.17.2)).

## [1.64.2] — 2026-12-03

### Changed
- Claude Code CLI 2.1.332 -> 2.1.335 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
- Home Assistant CLI 6.0.0 -> 6.1.1 ([release notes](https://github.com/home-assistant/cli/releases/tag/6.1.1)).
- Debian packages come from the 2026-12-02 snapshot (was 2026-11-26).
- Node.js 26.13.1 -> 26.14.0 ([release notes](https://github.com/nodejs/node/blob/main/doc/changelogs/CHANGELOG_V26.md#26.14.0)).
- The console's terminal socket uses `ws` 8.23.1 (was 8.23.0): it rejects malformed `Sec-WebSocket-Version` and compression window-bits header values ([release notes](https://github.com/websockets/ws/releases/tag/8.23.1)).
- The dashboard screenshot helper `ha-shot` uses `playwright-core` 1.65.2 (was 1.65.1; [release notes](https://github.com/microsoft/playwright/releases/tag/v1.65.2)).

Built on ha-agent-core 0.16.2 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.16.2)).

## [1.64.1] — 2026-11-27

### Fixed
- The morning briefing could say all was well while an alert condition held, such as a water leak. It is now given every alert the proactive alerts would raise on the same reading with the same `alert_*` options, critical ones first, whether or not `proactive_alerts` is on, and is asked to state them before anything else. Low batteries in the briefing follow `alert_battery_below` (default 15) instead of a fixed 20; at 0 the briefing does not mention batteries.
- When Home Assistant's states cannot be read, no briefing is sent and the log says why, instead of a briefing written from empty data.
- A briefing longer than 1500 characters is now cut at its end, not its beginning.

### Changed
- `ha-shot` no longer guesses the Home Assistant address: it stops with a message when `HA_URL` is not set. The app sets `HA_URL` at start, so screenshots taken inside it work as before.

Built on ha-agent-core 0.16.1 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.16.1)).

## [1.64.0] — 2026-11-27

### Added
- When Home Assistant serves HTTPS, the app's chat service checks the certificate on every connection to it. It is accepted when its chain leads to an authority Node trusts, or when it is a certificate kept under `/ssl` or named by the new `core_certificate_sha256` option (its SHA-256 fingerprint). Otherwise the log and a Home Assistant notification give the fingerprint. In this version the connection is still made; a later version may refuse it. The certificate's name is not checked. Home Assistant without HTTPS is not affected.

### Changed
- A device named by an alias can now be proposed: only when no entity matches by name or id, Home Assistant, asked for it by id, returns the very device it matched for the alias, and no other exposed device looks the same. Otherwise the matches are listed for you to choose.

Built on ha-agent-core 0.16.0 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.16.0)).

## [1.63.6] — 2026-11-26

### Added
- New options `alert_co2_margin`, `alert_battery_margin`, `alert_temp_margin` and `alert_humidity_margin` set how far back past its threshold a value must be before an active alert clears.

### Fixed
- A proactive-alert check that gets no usable list of states no longer clears the active alerts, so they are not notified again at the next check.
- When a device name is ambiguous, the answer lists every exposed device that answers to it, including those that carry the name only as an alias. A device matched by an alias is listed for you to choose, never proposed by itself.
- On Home Assistant 2026.12 a proposal names a device only when Home Assistant exposes it to its assistant. Since that release a partial name is answered with every exposed device whose name, alias or id contains the text, so a device that is not exposed, and whose id is part of an exposed device's id, could be proposed. Exposure is now read from Home Assistant's own list of exposed entities, through the Supervisor with the add-on's own token, whichever user's token the add-on was given; when that list cannot be read, nothing is proposed.
- On Home Assistant 2026.12 a device name that only appears inside other names is reported as not found, as on earlier releases.

### Changed
- A CO2 alert that is already active now clears 100 ppm below the threshold (`alert_co2_margin`), so a reading that hovers at the threshold raises one alert. The battery, temperature and humidity margins default to 0.
- Base image debian-base 9.5.2 → 9.6.0 (Debian 13.8, bashio 0.20.0) ([release notes](https://github.com/hassio-addons/addon-debian-base/releases/tag/v9.6.0))
- Debian packages come from the 2026-11-26 snapshot.
- Updated packages in the add-on's app: encodeurl 2.0.3, media-typer 1.1.1, negotiator 1.1.0, object-inspect 1.14.0, on-finished 2.4.2, qs 6.17.1, router 2.3.0.

Built on ha-agent-core 0.15.3 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.15.3)).

## [1.63.5] — 2026-11-26

### Changed
- The add-on image is built reproducibly: the base image, the Debian packages (from a dated snapshot), the Python packages (every distribution by hash) and the `ha` and `yq` binaries (by checksum) are pinned, and the build leaves no per-build state in its layers, so the same source gives the same image.
- Claude Code 2.1.328 → 2.1.332 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md))
- hass-mcp 0.6.1 → 0.6.2 ([release notes](https://github.com/voska/hass-mcp/releases/tag/v0.6.2))

### Fixed
- The engine session check no longer fails on a slow or emulated host whose engine needs more than 2 seconds for its first start; it now has one overall deadline.
- A warm session (`prompt_keep_warm`) warms on a host whose engine takes longer to start.
- Chromium (dashboard screenshots, Playwright MCP) no longer prints `[: ...: unexpected operator` on every start, and its rule that moves shared memory off a small `/dev/shm` now applies in the add-on's container, where the runtime stacks two mounts on `/dev/shm`.

Built on ha-agent-core 0.15.1 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.15.1)).

## [1.63.4] — 2026-11-19

### Security
- The console's terminal socket library `ws` 8.22.1 → 8.23.0 ([advisory](https://github.com/websockets/ws/security/advisories/GHSA-37g9-w4hg-h9qr)): a peer that floods Ping frames while it stops reading could make the server buffer Pong replies until it ran out of memory. Only a client already let in through Home Assistant could send such a flood.

### Added
- On a touch screen, a one-finger vertical swipe over the console's terminal scrolls its history like the mouse wheel on a desktop; a tap still focuses the terminal, and the end of a swipe no longer copies a selection that is still on screen.
- Hungarian for the texts the add-on writes itself (degrade, budget, refused-token and device-lookup notices).

### Changed
- The add-on is installed from a prebuilt image published by this repository's CI instead of being built on each device, so installing and updating no longer compile anything on the Home Assistant host.
- Claude Code 2.1.323 → 2.1.328 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md))
- Home Assistant CLI (`ha`) 5.7.0 → 6.0.0 ([release notes](https://github.com/home-assistant/cli/releases/tag/6.0.0))
- `@playwright/mcp` 0.0.85 → 0.0.86 ([release notes](https://github.com/microsoft/playwright-mcp/releases/tag/v0.0.86))
- The dashboard screenshot helper uses `playwright-core` 1.65.1.

### Documentation
- Permission prompts: on Amazon Bedrock, Google Cloud Agent Platform, Microsoft Foundry and Claude apps gateway, Claude Code starts a terminal session in auto mode; the docs explain how to get per-action prompts back with `extra_args`.

Built on ha-agent-core 0.15.0 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.15.0)).

## [1.63.3] — 2026-11-13

### Changed
- Claude Code 2.1.322 → 2.1.323 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md))
- The agent's instructions say that from Supervisor 2026.12 tools needing raw sockets (nmap,
  tcpdump) do not work, and point to curl and the Home Assistant API.

Built on ha-agent-core 0.14.0 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.14.0)).

## [1.63.2] — 2026-11-12

### Changed
- When Claude refuses the credential a prompt run signed in with, the run's result now says which
  one it was: the token or API key set in the add-on options (`durable`), or the sign-in made in
  the console (`login`). The option wins over a console login whenever it is set, so the advice
  after a refusal can point at the credential that was actually used.
- Home Assistant CLI (`ha`) 5.7.0 ([release notes](https://github.com/home-assistant/cli/releases/tag/5.7.0)):
  `--raw-json` now exits non-zero when the Supervisor answers with an error, and the CLI sends its
  own User-Agent.

Built on ha-agent-core 0.14.0 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.14.0)).

## [1.63.1] — 2026-11-11

### Security
- Node.js 26.13.0 → 26.13.1, a security release fixing vulnerabilities in its HTTP/2, TLS and
  HTTP handling
  ([release notes](https://github.com/nodejs/node/blob/main/doc/changelogs/CHANGELOG_V26.md#26.13.1)).

## [1.63.0] — 2026-11-10

### Added
- `prompt_keep_warm` (off by default): Assist questions can be answered from a Claude process
  that is already running, so a question skips Claude's start-up; how much sooner the answer
  comes depends on your hardware. The conversation is cleared after every question; camera
  questions, web answers and automation editing still start a fresh process. At most two
  processes are kept, about 180 to 230 MB of memory in all. See the Documentation tab.

### Changed
- Every Assist answer arrives sooner: it is returned as soon as Claude reports its result, no
  longer after the Claude process has finished shutting down.

### Fixed
- With an Anthropic API key set beside a console login, the account limits now report the API
  key, which is what Claude uses then; they used to show the subscription's limits.
- An Assist question that starts with "/" is answered as a question. It used to run as one of
  Claude's own commands, which could, for example, switch the model for later questions.
- A program that runs the `test` command by name gets the system one again. The bundled hass-mcp
  package installed a development launcher under that name ahead of it on the path; the launcher
  is no longer installed, and every image is now checked for a bundled command that hides a system
  command.

Built on ha-agent-core 0.13.1 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.13.1)).

## [1.62.6] — 2026-11-10

### Fixed
- Devices in an area that are off or unavailable are no longer refused as "matches more than one
  device". Asking for a light in an area now finds it whether it is on or off.
- When Claude cannot act on a request, the reason is now said in full after what it had already
  said; it is no longer cut short.
- A long secret in an answer no longer starts to appear on the screen before it is hidden.

Built on ha-agent-core 0.12.1 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.12.1)).

### Documentation
- A subscription login made from the console has a fixed lifetime set by the server, even while it
  is in use; the docs now say so and recommend the OAuth token for Assist and unattended use.

### Changed
- Claude Code 2.1.318 → 2.1.322 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md))
- `@playwright/mcp` 0.0.84 → 0.0.85 ([release notes](https://github.com/microsoft/playwright-mcp/releases/tag/v0.0.85))
- ccstatusline 2.2.33 → 2.2.34 ([release notes](https://github.com/sirmalloc/ccstatusline/releases/tag/v2.2.34))
- yq 4.54.1 → 4.54.3 ([release notes](https://github.com/mikefarah/yq/releases/tag/v4.54.3))

## [1.62.5] — 2026-11-05

### Fixed
- A Home Assistant tool that runs longer than 60 seconds, such as a script with a long delay, is
  cut off by Home Assistant itself, wherever the script had got to. Claude used to read only
  "The operation timed out." Now it is told the tool was cut off and may have stopped halfway,
  and the audit marks the call as failed.
- Correction to 1.62.4: a tool whose question had ended runs to its end only within Home
  Assistant's own limit of 60 seconds for one call. Past that, Home Assistant cancels it. The
  hour mentioned there is how long the add-on waits for a Home Assistant that never ends a
  request, not how long a tool may run.
- A very large answer from Home Assistant, from many devices that were each large, could run the
  add-on out of memory; it now has its own memory budget. Asking Assist for a device on an
  install too large for that now says Home Assistant's answer is too large, instead of asking
  you to try again.
- The console page reloads its stylesheets and scripts by itself, up to five times over about
  30 seconds, when they do not arrive, and then says the console could not load.
- The console's menus stay on the screen on a narrow window.
- A confirmed action or a console service call returns at once or completes in Home Assistant.
  Stopping or restarting the add-on does not stop a script it started: the script runs on in
  Home Assistant (measured on Home Assistant 2026.10.4).

Built on ha-agent-core 0.12.0 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.12.0)).

## [1.62.4] — 2026-11-05

### Fixed
- When a question to Claude ended while a Home Assistant tool was still running, for example
  a script with a delay, Home Assistant cancelled the tool wherever it had got to, and a
  script with several steps could stop halfway and leave a device on. The tool now runs to
  its end. A tool still running an hour after its question ended is given up on, and with 64
  requests already waiting for Home Assistant, new ones are refused with an error that says
  why. This affected 1.62.3.
  Built on ha-agent-core 0.11.5 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.11.5)).
- A background question that was stopped by its time limit, such as the health check or the
  morning briefing, was logged with an empty reason. The log now says how long it ran, the
  session, how many requests it made and the last error from the API.
- The start log no longer asks you to log in when you are already signed in from the console.
  The notice appears only when there is no login at all.

## [1.62.3] — 2026-11-04

### Fixed
- On a Home Assistant with a large number of entities (a states list over 1 MiB), every confirmed
  action through Assist failed with "I couldn't look the devices up". The states list is now read
  as it arrives, and a large tool catalog, live context or tool answer no longer leaves the agent
  without an answer. An answer from Home Assistant that stops halfway now fails at once instead
  of leaving the request waiting.
  Built on ha-agent-core 0.11.4 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.11.4)).
- A power cut could leave Claude's `settings.json` empty. The status line, the console's safety
  hooks (backup before a risky change, action log, notification when input is needed) and the
  setting that lets the add-on count transcripts before Claude deletes them were then skipped at
  every start with only a warning. An empty file is now repaired at start. A file with other
  content is never overwritten, and every write replaces the file whole or not at all.

### Changed
- Claude Code 2.1.312 → 2.1.318 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md))
- `@playwright/mcp` 0.0.83 → 0.0.84 ([release notes](https://github.com/microsoft/playwright-mcp/releases/tag/v0.0.84))
- ccstatusline 2.2.32 → 2.2.33 ([release notes](https://github.com/sirmalloc/ccstatusline/releases/tag/v2.2.33))
- Base image Debian base 9.5.1 → 9.5.2 ([release notes](https://github.com/hassio-addons/addon-debian-base/releases/tag/v9.5.2)): updated time-zone data

## [1.62.2] — 2026-10-29

### Fixed
- Changing the personal skills repository (`skills_git`) now replaces the cached clone with a fresh clone of the
  new repository; before, the previous repository kept being pulled and the new one was never used.
  Built on ha-agent-core 0.11.3 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.11.3)).

## [1.62.1] — 2026-10-29

### Changed
- The configuration folder is declared with the map type `app_config`; the Supervisor deprecated `addon_config`
  and logged a warning at every start. The folder is the same one, mounted at the same path.
  Needs Supervisor 2026.07.1 or newer; an older Supervisor keeps the installed version until it is updated.
- Built on ha-agent-core 0.11.2 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.11.2)):
  the `hass-mcp` registration follows the current Home Assistant URL and token at every start, so a
  changed token replaces it and a removed token unregisters it.
- Claude Code 2.1.310 → 2.1.312 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md))
- Node.js 26.12.1 → 26.13.0, now Long Term Support ([release notes](https://github.com/nodejs/node/blob/main/doc/changelogs/CHANGELOG_V26.md#26.13.0))

## [1.62.0] — 2026-10-26

### Added
- New option `protect_secrets`, on by default: Claude can no longer read or change the files where
  Home Assistant keeps credentials — `secrets.yaml`, `.storage/auth`,
  `.storage/auth_provider.homeassistant`, `.storage/core.config_entries`,
  `.storage/application_credentials`, `.cloud/`, the TLS private keys in `/ssl` — nor open the
  archives in `/backup`. The app now ships its own AppArmor profile: the console, every tab, the
  Prompt API and everything Claude runs are confined so that the kernel refuses these files, and
  Claude Code checks each tool call first so it gets a clear reason instead of an error. The
  documentation's new "Security and privacy" section lists what is protected and what is not. On a
  host without AppArmor only the tool-call check is on, and the start-up log says so. Turn the
  option off to give Claude the files. Whenever the app starts with less protection than before
  (the option turned off, or the kernel half lost), Home Assistant shows a notification with the
  reason.

### Changed
- The `ha-debug` skill lists integrations through the Home Assistant API instead of reading
  `.storage/core.config_entries`.
- The container's health check runs on a static shell.
- Claude CLI 2.1.309 → 2.1.310.
- hass-mcp 0.6.0 → 0.6.1.

## [1.61.0] — 2026-10-23

### Added
- Web answers for the companion chat, opt-in with `chat_web` (and `chat_web_domains` for the
  sites whose pages may be opened). A web answer is text only and has no access to the home:
  no entities, memory, history or actions. Web search is not limited by domain; opening a page
  is allowed only on a listed domain. See the documentation for what leaves your network.

### Changed
- Claude CLI 2.1.308 → 2.1.309.

## [1.60.0] — 2026-10-22

### Added
- The Prompt API accepts `memory`: facts the user chose to keep across conversations, sent by
  the integration with a request and handed to the agent as data. When a message asks to
  remember or forget something, the answer carries `memory_change` for the integration to
  apply. `memory` is listed in `request_fields`, and `/api/status` publishes
  `memory_max_bytes` (16 KiB). The add-on keeps no copy of the facts; the audit log records
  only their number.

### Changed
- A confirmed action no longer runs a model. The add-on calls the Home Assistant action for each
  target itself and answers with `actions` (target, `ok`, and Home Assistant's `error` when it
  failed). The answer is `200` only when every action was carried out, otherwise `502`
  (`action_failed`) with the same `actions`, so a client can never report "done" after a failure.
  A failed action no longer marks the Home Assistant connection as down. `chat_model_write` stays
  accepted but has no effect.
- Built on ha-agent-core 0.10.0
- Custom instructions now apply after a restart, and so does every later update of the bundled
  instructions. The console reads them from `/data/home/.claude/CLAUDE.md` in every working
  directory; the add-on rewrites its own block of that file at each start and keeps everything
  you added outside the block. An earlier copy in the config folder (`/homeassistant/CLAUDE.md`)
  is renamed to `CLAUDE.md.previous`.
  ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.10.0)).
- Claude CLI 2.1.301 → 2.1.308.
- Node.js 26.12.0 → 26.12.1.
- Pillow 12.3.0 → 13.0.0.
- Home Assistant CLI 5.5.0 → 5.6.0.
- Base image Debian base 9.5.0 → 9.5.1.

### Fixed
- A camera question asked right after the add-on restarts is retried once when its first run
  stopped while starting up, instead of ending as a failed read.
- A chat read whose Home Assistant token Home Assistant refuses (HTTP 401/403) now ends as a
  degraded read with reason `ha-token-refused` and a localized text naming both causes (a revoked
  token, or a non-administrator's token while the MCP Server requires an administrator) and how to
  fix each, instead of the model guessing. This also holds for a chat answer shown as it is
  written: once the token is refused no further model text is shown, so the answer is not left
  as half a sentence, and the reply is marked as partial.
- The Configuration tab showed the raw keys `quick_prompts`, `alert_temp_entities`,
  `alert_co2_above` and `alert_humidity_enabled`/`_low`/`_high` instead of a name and description.
  They are now translated in English, Polish and Ukrainian, and a test fails when any option lacks
  a name and description in a shipped language.

### Documentation
- **Clarified skills and plugin removal in DOCS.md.** Skills must sit in a top-level folder with a
  `SKILL.md`, and removing a `plugins` or `marketplaces` entry does not uninstall it; the docs now
  name the console commands for that. Docs-only.

## [1.59.14] — 2026-10-16

### Added
- `/api/status` publishes `ha_mcp_auth` (`ok`, `unauthorized`, `unreachable` or `null`): whether
  Home Assistant accepts the add-on's token on its MCP endpoint, checked at start, every five
  minutes and on every answer a run gets, so a refused token shows before the first chat. While the
  token is refused the timer does not check, because Home Assistant counts each refusal as a failed
  login. Home Assistant 2026.10 can require an administrator for its Model Context Protocol
  Server; a non-administrator's token is then refused and reads as `unauthorized`.

### Changed
- Built on ha-agent-core 0.9.2
  ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.9.2)). The add-on log
  line for a refused token also names the MCP Server's administrator requirement as a cause.
- Claude CLI 2.1.300 → 2.1.301.

## [1.59.13] — 2026-10-15

### Changed
- Built on ha-agent-core 0.9.1 ([release notes](https://github.com/LayerTM/ha-agent-core/releases/tag/v0.9.1)):
  Express 5.3.0 brings `qs` 6.16.0, which fixes
  [GHSA-w7fw-mjwx-w883](https://github.com/websockets/ws/security/advisories/GHSA-w7fw-mjwx-w883),
  [GHSA-4mjr-xmp4-gh2g](https://github.com/websockets/ws/security/advisories/GHSA-4mjr-xmp4-gh2g) and
  [GHSA-x5fp-wj9c-mxmx](https://github.com/websockets/ws/security/advisories/GHSA-x5fp-wj9c-mxmx). The add-on was not
  exposed: query strings use Express's default simple parser and no URL-encoded bodies are
  accepted, so `qs` never reads a request. The dashboard screenshot helper uses `playwright-core`
  1.64.1 (was 1.64.0).

## [1.59.12] — 2026-10-15

### Changed
- Routine dependency update: the bundled Claude CLI 2.1.295 → 2.1.300
  ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)), Node.js
  26.11.1 → 26.12.0 ([changelog](https://github.com/nodejs/node/blob/main/doc/changelogs/CHANGELOG_V26.md#26.12.0)),
  ccstatusline 2.2.30 → 2.2.32 ([releases](https://github.com/sirmalloc/ccstatusline/releases)).

## [1.59.11] — 2026-10-09

### Added
- **Built on ha-agent-core 0.9.0.** An expired or revoked Claude sign-in is now reported as such
  instead of as a generic model error. `GET /api/status` publishes `auth` (`ok`, `expired` or
  `unknown`, and since when), kept across restarts and computed without running the agent; a
  degraded reply during a prompt names the reason, and a write whose run is refused for the sign-in
  answers `503` (`auth_expired`) instead of `500`, and is not retried.

### Changed
- Routine dependency update: the bundled Claude CLI 2.1.294 → 2.1.295
  ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).

## [1.59.10] — 2026-10-08

### Fixed
- **Built on ha-agent-core 0.8.2.** Named devices are found again on Home Assistant 2026.10. Its
  live-context tool no longer puts `success: true` beside the result, and the core read every
  answer without it as no match, so switching or otherwise acting on a device named in the request
  was refused as unknown. A result is now read unless Home Assistant marks the call as an error or
  says `success: false`; answers from earlier Home Assistant versions are read as before.

### Security
- **Built on ha-agent-core 0.8.2.** `proxy-addr` (the Express dependency that resolves client
  addresses behind proxies) moves to 2.0.8, fixing
  [GHSA-jqcg-44mw-7w3h](https://github.com/websockets/ws/security/advisories/GHSA-jqcg-44mw-7w3h) (IP spoofing through an
  IPv4-mapped IPv6 trust subnet). The add-on's own server was never exposed to it — neither of the
  core's Express apps enables `trust proxy`, and nothing in it reads `req.ip` or `req.ips` — but the
  dependency is updated regardless.

### Changed
- Routine dependency updates:
  - Node.js 26.10.0 → 26.11.1 ([changelog](https://github.com/nodejs/node/blob/main/doc/changelogs/CHANGELOG_V26.md#26.11.1)).
  - The bundled Claude CLI 2.1.286 → 2.1.294 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).

## [1.59.9] — 2026-10-01

### Added
- **Built on ha-agent-core 0.8.1.** The add-on now states which core it runs:
  `GET /api/status` publishes `core_version` and `core_commit`, and the
  console's listening line in the add-on log ends with
  `(core X.Y.Z, commit <12 hex>)`.

### Fixed
- **Built on ha-agent-core 0.8.1.** Background loops (used for things like
  usage and account-limit polling) are now tracked reliably end to end: a
  loop killed while waiting out its interval used to report its own stop up
  to a whole interval late, and a service restart used to leave the previous
  run's loops going alongside the new ones instead of replacing them. Both
  are fixed, so a stopped loop is reported promptly and a restart always
  leaves exactly one copy of each loop running.

### Changed
- Routine dependency updates:
  - The bundled Claude CLI 2.1.282 → 2.1.286 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
  - yq 4.53.6 → 4.54.1 ([release notes](https://github.com/mikefarah/yq/releases/tag/v4.54.1)).
  - The add-on base image 9.4.0 → 9.5.0 ([release notes](https://github.com/hassio-addons/app-debian-base/releases/tag/v9.5.0)): underlying Debian image updated to 13.7.
  - Playwright MCP 0.0.82 → 0.0.83 ([release notes](https://github.com/microsoft/playwright-mcp/releases/tag/v0.0.83)): bug fixes only, including a Docker-image fix for orphaned browser processes.

## [1.59.8] — 2026-09-24

### Fixed
- **Built on ha-agent-core 0.7.9.** A device named in Assist is now resolved
  to its real entity id by Home Assistant. Before, the entity id in a
  proposal could be invented from the name, so the id shown for
  confirmation could differ from the device that was switched. Home Assistant's own
  matcher (names, aliases, exposure) now picks the one exposed entity the
  name refers to; the same lookup fills every `entity_id` of an automation
  draft. A name that matches no exposed device, or more than one, is not
  proposed: the answer says which name was not found, or lists the devices
  it could mean.

### Changed
- Routine dependency updates:
  - The bundled Claude CLI 2.1.281 → 2.1.282 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).

## [1.59.7] — 2026-09-24

### Fixed
- **Built on ha-agent-core 0.7.7.** An answer containing an emoji (or any
  other character outside the Basic Multilingual Plane) no longer fails in
  the Home Assistant conversation agent: a streamed answer could be cut in
  the middle of such a character, and the integration rejected the broken
  line together with the whole answer. The same rule now applies to the
  stored conversation history and the agent's error output. Reported as
  [LayerTM/claude-ha#73](https://github.com/LayerTM/claude-ha/issues/73).

### Changed
- Routine dependency updates:
  - The bundled Claude CLI 2.1.278 → 2.1.281 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
  - Node.js 26.9.0 → 26.10.0 ([changelog](https://github.com/nodejs/node/blob/main/doc/changelogs/CHANGELOG_V26.md#26.10.0)).

## [1.59.6] — 2026-09-19

### Changed
- Routine dependency updates:
  - The bundled Claude CLI to 2.1.278.
  - Playwright MCP 0.0.81 → 0.0.82 ([release notes](https://github.com/microsoft/playwright-mcp/releases/tag/v0.0.82)):
    a page's WebMCP tools now appear directly in the tool list as `webmcp_<tool>`,
    replacing `browser_webmcp_list` / `browser_webmcp_call`; adds
    `browser_emulate_media` (colour scheme, reduced motion, print media) and
    fixes for a failed file upload and for storage-state capture on origins with
    a service worker.

## [1.59.5] — 2026-09-18

### Changed
- **Built on ha-agent-core 0.7.6.** The token the add-on's core sends to Home
  Assistant no longer travels on a command line — it used to ride along as a
  curl flag, which is readable by anything else running in the container for
  as long as that call is in flight; it now goes to curl as standard input
  instead, with no change in what any call does or returns.
- **The start-up token and address checks now wait for Home Assistant Core.**
  The add-on and Core start together with nothing ordering the two, so on a
  slow start the add-on could ask both questions before Core was listening —
  reporting the token as "could not be checked" and falling back to a default
  address as if those were Home Assistant's real answers. Both checks now
  retry for a few seconds until Core answers, or give up after eight seconds
  each so start-up is never blocked for more than sixteen seconds combined.
- Routine dependency update: the bundled Claude CLI to 2.1.277.

## [1.59.4] — 2026-09-18

### Changed
- **Built on ha-agent-core 0.7.5.** A Home Assistant token this add-on's core
  rejects no longer looks like nothing happened. At start-up the add-on now
  asks Home Assistant whether its token is accepted and logs one of three
  answers — accepted, refused (naming the Home Assistant token as the thing
  to check), or could not be checked — instead of announcing any non-empty
  token as "configured". A later refusal from Home Assistant itself is now
  logged too, worded as Home Assistant's own answer, instead of only showing
  up to the agent as a tool being unavailable. No token is ever logged.
- **The background loops now reach the Log tab.** The usage upkeep, the
  proactive monitor, the morning digest and the alerts loop each wrote into a
  file the Log tab never read, so none of their lines were visible — this
  includes the empty offline-watch-list message 1.59.3 added, which was
  written but never actually shown until now. Each accepted connection to the
  relay is also logged once, with no credential in the line.

## [1.59.3] — 2026-09-18

### Changed
- **The Configuration tab now explains the offline/network watch.**
  `alert_offline` and `alert_offline_entities` had no description in any
  language, so enabling Proactive Alerts gave no hint that the offline check
  watches nothing until an entity is added to the list below it.
- **Built on ha-agent-core 0.7.3.** When Proactive Alerts and the offline/
  network check are both on but `alert_offline_entities` is empty, the add-on
  log now says so once at startup (`offline watch: no entities configured`)
  instead of staying silent — a silence that looked identical to "watching,
  all clear."

### Fixed
- **A stray typewriter quote in the Polish translation.** Every quoted phrase
  now opens and closes with the correct punctuation mark.

## [1.59.2] — 2026-09-18

### Fixed
- **`alert_offline_entities`'s image-side fallback is gone too.** 1.59.1 removed
  the hardcoded default from this add-on's own `config.yaml`, which stops a
  fresh install, or one that already has the option key, from getting a
  specific device id seeded into its options. It could not reach an install
  whose saved options predate the option's existence entirely — those got the
  same id from a fallback built into the ha-agent-core image itself, which
  this release's core pin (below) removes. This is a **different** case from
  an install whose saved options already have `alert_offline_entities` written
  into them with the old value: nothing here — no pin, no default change —
  ever rewrites an already-saved option. Removing an old value already sitting
  in an install's own configuration needs an explicit edit there.

### Changed
- **Built on ha-agent-core 0.7.2.** The prompt API's relay now settles the
  calls still in the air when it shuts down, instead of only when a run ends,
  so an add-on stopped mid-call no longer erases what a revoke would have
  written. `cc-hook-audit` can now mark a failed Home Assistant action
  `(failed)` in `claude-audit.log`; this add-on has registered the hook for
  that event since 1.59.1, so the marker reaches a console session with this
  release.

## [1.59.1] — 2026-09-18

### Fixed
- **A failed write to `settings.json` at startup no longer logs as success.**
  Seeding or migrating the console's safety hooks and status line moved the
  rewritten file into place without checking whether that move succeeded, so
  a `/data` gone read-only produced "Safety hooks configured" / "Status line
  configured" in the add-on log while nothing had actually been written.
- **`alert_offline_entities` no longer defaults to a specific device, in this
  add-on's own configuration.** The default in `config.yaml` is now an empty
  list, so new installs — and any install that already has the option key —
  stop getting the previous default's entity id seeded into their options; see
  DOCS.md for adding your internet gateway or another critical device. An
  install whose saved options predate the option entirely still gets it from a
  fallback carried inside the bundled ha-agent-core image; removing that is
  tracked for a future update.

### Changed
- Routine dependency update: the bundled Claude CLI to 2.1.276.

## [1.59.0] — 2026-09-18

### Changed
- **Built on ha-agent-core 0.5.0.** The web console's pages, colours and icons
  now come from the shared core, filled in with this add-on's names
  (`app/adapter/branding.json`) and palette (`app/adapter/theme.json`); the
  add-on no longer ships or downloads them itself. Its terminal font is the
  core's own bundled copy, so nothing is fetched from the internet at build
  time. The console, startup page and prompt server now log the address they
  bound, not just the port.
- **The usage report reads only what changed since the last call.** Following
  ha-agent-core's adapter API 5, `agent-usage` names and parses the CLI's
  transcript files instead of printing all usage at once; the totals live in
  `/data/usage-cache.json`, so a transcript that is deleted or no longer
  listed keeps its counted usage.

### Added
- **`transcript_retention_days`** (default 30, 0 = keep): conversation
  transcripts not written to for this many days are deleted automatically
  by the shared core's daily upkeep, which counts a transcript's usage
  before removing it. The CLI's own transcript cleanup is pushed out of
  the way (to its longest practical setting) so it can never delete a
  transcript first — 0 keeps transcripts, short of that ~10-year backstop.

## [1.58.1] — 2026-09-18

### Changed
- Routine dependency updates: the bundled Claude CLI (2.1.275) and `ccstatusline`
  (2.2.30), pinned against their published checksums.

## [1.58.0] — 2026-09-17

### Changed
- **Built on ha-agent-core 0.4.0.** The start-up, provisioning, health check,
  morning briefing and usage report now come from the shared core; Claude Code's
  own steps are supplied to it. Start-up, provisioning and notifications log and
  behave as before.
- **Prompt API runs reach only Home Assistant's tools.** The local relay to
  Home Assistant's MCP server passes only `initialize`, `ping`, notifications,
  `tools/list` and `tools/call`; resources, prompts and other methods are
  answered by the relay and never reach Home Assistant.

### Added
- **The usage report says whether console usage could be read.** `/api/usage`
  and `ha-usage --json` add `available` and, when reading failed, `error`; the
  prompt API usage is reported either way.

## [1.57.2] — 2026-09-17

### Fixed
- **The morning digest is sent again.** The digest passed its prompt in a way
  Claude Code's command line does not accept, so the call failed and no
  briefing was sent, without any message. The prompt now goes in the same way
  as for the health check, the call has a time limit, and a briefing that
  cannot be written or delivered is logged in `/data/digest.log`.

## [1.57.1] — 2026-09-17

### Changed
- **The bundled command-line tools are installed from a lockfile with checked
  install scripts.** The Playwright MCP server (`playwright-mcp`) and the status
  line (`ccstatusline`) are installed from recorded package versions and
  integrity hashes, in the same checked way as the add-on's other dependencies,
  instead of with a global `npm install`. The commands stay where they were.
- **The Node.js download is checked against a recorded SHA-256** before it is
  unpacked; a download that differs stops the image build.

## [1.57.0] — 2026-09-17

### Added
- **The Prompt API reports its size limits and explains every refusal with a
  code.** `/api/status` now also publishes `prompt_max_bytes` and
  `body_max_bytes`, and every error answer carries a stable `code` (plus `field`
  or `limit_bytes` where they apply) next to the message. Existing fields keep
  their meaning.

### Changed
- **Chat requests now run inside [ha-agent-core](https://github.com/LayerTM/ha-agent-core)
  0.3.0.** The part that is specific to Claude Code (its command line and how its
  output is read) stays in this add-on. The chat answers the same way, with the
  same permissions.
- **Dependencies are installed with checked install scripts.** Only the install
  scripts that have been reviewed are run, and the add-on image no longer
  contains packages that are only needed for development.

### Fixed
- **The periodic health check no longer reports a harmless Home Assistant
  warning, and no longer misses real problems next to a long one.** Each
  connection the add-on makes to Home Assistant's MCP server leaves a long
  warning in the Home Assistant log ([home-assistant/core#182323](https://github.com/home-assistant/core/issues/182323)).
  One such warning filled everything the check looked at, so the check reported
  it and saw nothing else. The check now reads the newest log entries, each
  shortened if it is long, and leaves out the known harmless ones.

## [1.56.13] — 2026-09-17

### Added
- **The add-on names its agent on `/api/status`.** Besides the existing fields it
  now reports `engine` (`claude`), `engine_version` (the Claude Code version, the
  same value `claude_version` keeps carrying) and `request_fields`, the request
  fields the Prompt API accepts. Nothing existing changes meaning, so the
  integration works as before; a newer integration can use these fields to adapt
  to the agent. Built on [ha-agent-core](https://github.com/LayerTM/ha-agent-core)
  0.2.0.

### Changed
- **Bundled Claude Code updated to its latest release.**
  - Claude Code 2.1.273 → 2.1.274 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
    This is the version a new installation starts with, and the one used when
    `auto_update` is off; with `auto_update` on (the default) Claude still updates
    itself at start as before.
- **The console's terminal library is compiled against the bundled Node.js**
  instead of headers downloaded during the build.

## [1.56.12] — 2026-09-16

### Changed
- **The console, the chat API and the shared helper scripts now come from
  [ha-agent-core](https://github.com/LayerTM/ha-agent-core) 0.1.0.** The add-on
  pins that release and checks the downloaded archive against the recorded
  SHA-256 before it builds anything from it. What is specific to Claude Code
  stays in this add-on. Nothing changes for you: the same options, commands,
  paths under `/data`, chat answers and console. Your login, settings, hooks,
  uploads and daily chat spend carry over as they are.
- **Node.js updated to its latest release.**
  - Node.js 26.8.2 → 26.9.0.

## [1.56.11] — 2026-09-16

### Changed
- **Bundled Claude Code updated to its latest release.**
  - Claude Code 2.1.272 → 2.1.273 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
    This is the version a new installation starts with, and the one used when
    `auto_update` is off; with `auto_update` on (the default) Claude still updates
    itself at start as before.

### Fixed
- **A skill removed from `skills_git` is removed from the add-on.** Skills
  deleted from the repository used to stay in `~/.claude/skills`. They are now
  removed on the next start; your own skills and the bundled ones are left
  alone. Skills deleted from the repository before this update are not known to
  the add-on and stay until you remove them. A skill the repository provided is
  removed with any changes you made to it in the add-on, so keep your own edits
  under a name of your own.
- **Every audit record is written whole.** The file path of a recorded edit is
  now cut to 300 bytes, like the recorded command and arguments already were,
  and a whole record to 1000 bytes, so a very long record can no longer be split
  by a line the prompt API writes at the same moment.
- **One model, one row in the per-model token list.** A chat model chosen with a
  context-window suffix, such as `claude-opus-5[1m]`, was listed as
  `claude-opus-5_1m_`, next to the same model's console row as `claude-opus-5`.
  Chat requests now name the model as the console does, so its tokens add up in
  one row. Requests made before this update keep the old name, so both rows can
  appear in the recent per-model list until those requests are more than 7 days
  old.
- **Old chat transcripts are removed even when the prompt API is off.** Since
  1.56.9 the transcripts earlier versions saved are removed at start, but only
  when the prompt API was switched on. They are now removed at every start. If
  removing one fails (the add-on log says so), its tokens now count as console
  usage in `ha-usage` and the token sensors until it is removed.

## [1.56.10] — 2026-09-15

### Fixed
- **Chat requests count in token usage again.** Since 1.56.9 chat requests keep no
  session history, and that history was where their tokens were counted. Each
  chat request's audit line now records the tokens it used, per model and across
  retries, next to its cost, and `ha-usage` (and the integration's token and cost
  sensors) read chat usage from those lines. Chat tokens from before 1.56.9 were
  counted from the history that release removed, so they are no longer in the
  all-time totals.
- **Chat cost is read only from the prompt API's own audit lines.** The cost total
  summed any `cost=$…` it found in the audit log, including the arguments of an
  action recorded there, which could inflate it. The cost of a retried request
  now also includes every attempt, as the daily budget already did.
- **One audit record, one line.** A newline or carriage return inside a recorded
  argument could start a line of its own in the audit log; the audit and backup
  hooks now write every control character as a space.

## [1.56.9] — 2026-09-15

### Fixed
- **Chat requests no longer leave a transcript behind.** Every Assist request used
  to save its session, including the home state it read, under the add-on's
  storage, and nothing removed them. Requests now save nothing, and the transcripts
  earlier versions left are removed when the add-on starts.
- **The chat bridge does not run unaudited.** If the audit hook for chat requests
  is missing, the add-on log shows an error and the prompt API does not start,
  instead of carrying out actions that `ha-audit` would not record.

## [1.56.8] — 2026-09-15

### Changed
- **Chat requests use about half the tokens.** Each Assist request starts a
  short-lived Claude that answers from your home's state. It used to carry
  everything the interactive console has: your console settings, hooks, plugins and
  skills, every built-in tool, and every Home Assistant tool — including the action
  tools a question can never use. It now gets only what the request needs: for a
  question, the tool that reads your home; for a confirmed action, exactly the
  actions you confirmed; for a camera question, those plus reading the one snapshot.
  Measured on the same requests, input tokens before → after: a question
  22,400 → 10,400, a confirmed action 33,300 → 7,400 (it also no longer spends a
  step trying to read the home first), a camera question 24,600 → 12,400. A
  repeated identical request is usually served from the prompt cache; a camera
  question that finds the cache cold writes it and costs more than before, and the
  ones after it cost about a third. Answers are unchanged; the console is
  unaffected, and every Home Assistant action a chat request takes is still written
  to the audit log with its arguments.
- **Chat requests no longer read the console's settings:** a `model` or `env` saved
  in the console's Claude settings no longer reaches Assist, while the `chat_model`
  options still do.

### Added
- **A model per kind of chat request.** Two optional options, `chat_model_write`
  (carrying out an action you confirmed) and `chat_model_camera` (questions answered
  from a camera snapshot). Both are empty by default, so an existing installation
  keeps using `chat_model` exactly as before; a voice turn keeps
  `chat_model_voice` when that is set.

## [1.56.7] — 2026-09-15

### Fixed
- **Remote Control starts in the folder you already trust.** With `remote_control` on,
  the Remote Control tab ran in a separate folder (`/data/workdir`) that Claude had
  never been told to trust, so it stopped with "Workspace not trusted" even for a
  signed-in subscription — and the tab then wrongly said a full login was missing. It
  now runs in the same folder as the Claude tab, which is the one you accept the trust
  prompt for, and when it stops it points at the reason Claude printed instead of
  assuming a login problem.

## [1.56.6] — 2026-09-15

### Fixed
- **`ha-shot` takes a screenshot of the dashboard again.** Two things stopped it:
  - Where Home Assistant listens on port 80 (for example on current Home Assistant OS
    builds), it reported "authentication failed — the HA Token was rejected" with a
    valid token. The frontend only accepts a token handed to it for the page's own
    address, and a browser writes that address without the default port, so
    `http://homeassistant:80` never matched. The address is now taken the way the
    browser sees it.
  - Once signed in, it could save the "Loading…" screen instead of the dashboard: it
    decided the page was ready from internal flags that the current frontend no longer
    has. It now waits until the frontend has removed its loading screen, and if the
    dashboard has not rendered within 30 seconds it stops with an error rather than
    saving a picture of an unfinished page.

## [1.56.5] — 2026-09-15

### Changed
- **Bundled components updated to their latest releases.**
  - Claude Code 2.1.263 → 2.1.272 ([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)).
    This is the version a new installation starts with, and the one used when
    `auto_update` is off; with `auto_update` on (the default) Claude still updates
    itself at start as before.
  - Node.js 26.8.1 → 26.8.2 ([changelog](https://github.com/nodejs/node/blob/main/doc/changelogs/CHANGELOG_V26.md#26.8.2)):
    OpenSSL 3.5.8, npm 11.19.1.
  - Playwright MCP 0.0.80 → 0.0.81 ([release notes](https://github.com/microsoft/playwright-mcp/releases/tag/v0.0.81)):
    adds `browser_webmcp_list` / `browser_webmcp_call` for pages that publish WebMCP
    tools, and closes a headless browser after an hour without tool calls (the next
    call starts a new one).
- **Releases can no longer ship an outdated component.** Every pinned upstream in the
  image now names where its releases come from, right beside the pin. A release is
  refused while any of them is behind, and a daily build on the newest releases of all
  of them catches an upstream that breaks the add-on before a release carries it —
  including a Claude Code update that stops accepting an option the chat bridge
  passes to it.

## [1.56.4] — 2026-09-14

### Added
- **Your whole account's limit usage, not just this add-on's.** The usage figures
  the companion integration shows have always been this add-on's own: what Claude
  spent here, on this machine. They say nothing about the limits your Claude
  subscription actually runs into, which you also hit from your laptop, your
  desktop and every other session. A new `/api/account_limits` endpoint publishes
  the account's rate-limit utilisation — the session bucket, the weekly bucket and
  a weekly bucket per model where your plan has one — each as a percentage, with
  when it resets and how severe it is. The integration turns those into sensors,
  so a dashboard can say "82 % of the week is gone" before Claude stops replying.
  It carries no token counts and no money: a subscription's limits are percentages.
  If you sign in with an **API key** instead of a subscription, nothing changes for
  you — an API key has no such buckets, so the endpoint says so and the integration
  creates no limit sensors at all, leaving your existing usage and cost sensors
  exactly as they are.

## [1.56.3] — 2026-09-11

### Fixed
- **The status line now uses the full width of the console.** Claude starts with the
  add-on, before any console is open, so its status line was first drawn for 80
  columns and then kept that way: Claude redraws the line only when something
  happens (a reply, a mode or model change), not when the terminal is resized. The
  line stayed cut off with "…" however wide the console was, until the first
  message. Claude now redraws it every 30 seconds as well, so after opening or
  resizing the console it catches up within half a minute. Existing installations
  get the interval on the next start; an interval you have set yourself is kept.

  This is polling: one status line run every 30 seconds while Claude is running,
  whether or not the console is open. Measured at about 0.13 s of CPU per run on a
  4-core ARM virtual machine, which is about 0.4 % of one core; slower hardware
  pays proportionally more. To change it, set `statusLine.refreshInterval` (in
  seconds) in `/data/home/.claude/settings.json`.

## [1.56.2] — 2026-09-11

### Fixed
- **Switching proactive alerts off now clears the active-alerts sensor.** The add-on
  kept publishing the last set the alerts loop had saved, so after alerts were
  turned off the integration's sensor showed a frozen state that nothing would
  update — an alert that was active at that moment stayed on for good. With
  `proactive_alerts` off the status now reports no set, as documented, and the
  loop's saved state is dropped when the add-on starts, so an anomaly that is still
  present when alerts are switched back on is notified again.

## [1.56.1] — 2026-09-10

### Fixed
- **A toolbar menu no longer stays open behind whatever it opened.** Menus were
  closed from a list kept by hand, and the menu added in 1.56.0 was not on it, so
  it hung over the console until something else was clicked. Every menu is closed
  now, including any added later.

## [1.56.0] — 2026-09-10

### Changed
- **Restarting Claude no longer needs an update first.** The restart used to appear
  only as the last step of an update that changed the version, so on an install
  that was already current there was no way to reach it — nor the warning it
  carries when someone else is watching. The ⬆ button is now a small menu with
  both: update the Claude CLI, or restart Claude on its own. The restart asks the
  same question either way, and neither touches the add-on itself.

## [1.55.0] — 2026-09-10

### Changed
- **The chat-health window now says how much of itself it measured.** The health
  summary published to the integration carries the span its runs cover, and on an
  install upgraded from an older version most of those runs predate the add-on
  recording times at all. The span was then computed from the few that had one —
  correctly, but with nothing to say so, which made a window of dozens of chats
  look frozen on a single old date. It now publishes `window_dated` beside the
  bounds: how many runs they were measured from, so a one-sample point can be
  told apart from a window that has stopped moving.

## [1.54.0] — 2026-09-09

### Changed
- **Restarting Claude now asks first when someone else is watching.** There is one
  Claude here, shared by every browser that opens the console — so restarting it
  stopped whatever it was doing for all of them, and the button said nothing
  about that. It now says how many other browsers are attached and what the
  restart does to them, and waits for you to agree. The session itself is
  untouched: any device can still pick up where another left off.
- **The console is now sized by the largest screen watching it, not the last one
  to arrive.** Opening the console on a phone used to shrink the shared window
  for the desktop already using it, and it stayed shrunk. The window now follows
  the largest viewer; a smaller screen sees part of it instead of resizing it for
  everyone.

## [1.53.0] — 2026-09-09

### Added
- **The panel now tells you the console is starting.** Restarting the add-on left
  the Home Assistant panel blank for as long as the add-on took to get ready —
  and a blank panel looks exactly like a broken one, with nothing to say whether
  waiting would help or how long it might take. The panel now shows
  "Starting the console…" from the first second of the restart and opens the
  console by itself the moment it is ready. A panel that was already open says
  the same thing, instead of "Reconnecting…" — there was nothing to reconnect to
  yet.

## [1.52.0] — 2026-09-09

### Changed
- **The add-on now builds the same way twice.** The Claude Code binary inside the
  image was installed by fetching a script from the internet and running it,
  which always took whatever release was current that minute. Two builds of the
  same add-on version could therefore contain different versions of Claude, and
  the only thing standing between the build and the network was trust.

  The version is now written down in this repository like every other pinned
  tool — and with it the SHA-256 of the binary for each architecture, so that
  **the download is refused unless it matches a checksum this repository
  records**. Nothing that was downloaded runs before it matches, and no script
  from the network is executed at any point. If the download is corrupted, or
  the file behind that version is replaced with a different one, the build stops
  instead of shipping it.

  Nothing changes for you day to day: it is the same Claude Code, the add-on
  still updates it in place, and a newer one still overrides the bundled copy.

## [1.51.1] — 2026-09-07

### Changed
- Housekeeping only, with no effect on how the add-on runs: it no longer ships
  its own copy of a container-init file that the base image already provides
  identically. One fewer thing to keep in step with upstream.

## [1.51.0] — 2026-09-07

### Fixed
- **The action log was blind to anything an assistant tool changed.** The add-on
  keeps a record of the Home Assistant–affecting things Claude does — service
  calls, edits to files under your config, Core restarts, safety backups — which
  you can read with `ha-audit`. It only ever watched Claude's shell and
  file-editing tools. Everything done through a connected tool server went
  unrecorded, and that stopped being theoretical in 1.50.0: the nine new tools
  that write to your dashboards each changed a dashboard and left the log empty.

  Those actions are now recorded, and not by naming the nine tools — a list like
  that is out of date the day a tool server adds something. The log now watches
  every connected tool and decides by what the tool *is*: the ones that only look
  are left out, and anything else is written down. **A tool the add-on has never
  seen counts as a change**, so a new way to alter something cannot slip through
  by being new. Reading your states, history or dashboards still adds nothing to
  the log, so it stays a record of what changed rather than of everything asked.

  A preview is now labelled as one: several dashboard tools can be asked to show
  what a change *would* do, and those used to be written down as if the change
  had happened.

  **This reaches installations that already have the add-on**, not only new ones.
  The hook settings live in storage that survives an update, so an earlier
  version of this fix would have shipped in the image and changed nothing for
  anyone already running it. If you have edited the hook yourself, your version
  is left exactly as it is.

  Nothing about what Claude is allowed to do has changed — this only makes what
  it did visible.

## [1.50.1] — 2026-09-07

### Fixed
- **Two deprecation warnings are gone from the add-on log.** The newer base image
  that came with 1.50.0 started complaining about two things this add-on was
  doing the old way: where it registers its own service with the container's
  init, and which helper it asks for its version number. Both were renamed
  upstream and both still worked, so nothing was broken — but a startup log that
  cries wolf twice on every restart makes the one warning that matters harder to
  notice. The add-on now uses the current form of each, and starts with a clean
  log again.

## [1.50.0] — 2026-09-07

### Changed
- **Everything the add-on is built from is back on its newest release.** The
  container now runs on **Node 26.8.1** on the current Home Assistant base image,
  with the bundled Home Assistant CLI, `yq`, the Home Assistant MCP server, the
  Playwright MCP server, the status line and the console's terminal font all
  refreshed to their latest versions. The console's own build and type-checking
  dependencies moved up too, which clears a security advisory that had been
  reported against one of them.

  The add-on itself behaves exactly as before. Verified with a full image build
  for the architecture this runs on, including the native terminal backend
  recompiled against the new Node, and the whole test suite green.

### Added
- **Claude can edit your dashboards now — if you have set an *HA Token*.** That
  is not a change the add-on makes; it arrives with the refreshed Home Assistant
  MCP server, which gained thirteen Lovelace tools. Four of them only look:
  listing your dashboards, their views and sections, and reading a dashboard's
  stored configuration. **Nine of them write** — adding, updating, moving and
  removing cards and views, replacing a whole dashboard configuration, and
  restoring one from a backup.

  Every write saves the dashboard's current configuration first, and those
  backups land under the add-on's persistent storage, so they survive restarts
  and updates and Claude can put a dashboard back the way it was. The tools also
  accept a dry run, so you can ask what a change would do before it happens.

  This is worth knowing before you ask Claude to tidy a dashboard up. It is
  available only with the *HA Token* option set — that token is what gives those
  tools access at all — so if you have left it empty, nothing here applies to
  you.

## [1.49.3] — 2026-09-05

### Fixed
- **The optional health monitoring has never actually run.** With
  `monitoring_interval_hours` set, the add-on was supposed to look over your Home
  Assistant log every few hours and message you if something looked wrong. Two
  things stopped it, and both were invisible: the command that does the reading
  was called in a way that left it with nothing to read, and the log it tried to
  fetch was removed from Home Assistant earlier this year, so what arrived in its
  place was the words "404: Not Found". Silence then looked exactly like good
  news — the check produced no message either way.

  The log now comes from the endpoint Home Assistant actually serves, the reply
  is checked rather than assumed, and — the part that matters most — **a check
  that cannot run now tells you so** instead of passing for a healthy one. You
  will get one message when it breaks and nothing further until it recovers, so a
  lasting problem does not turn into a notification every few hours.

  If you had this switched on, it was doing nothing. It works now.

## [1.49.2] — 2026-09-04

### Fixed
- **The console no longer wipes itself.** Everything on screen could vanish at
  once — a blank window with the prompt still there and the session still
  running — most noticeably when the console was open in more than one browser,
  but really on any reconnect: a refresh, a tab waking from sleep, a dropped
  network. The add-on was doing it to you. To make Claude re-draw its status bar
  at the browser's width, the terminal layer sent it Ctrl+L, three times on every
  connect and again after every resize. In Claude's interface Ctrl+L means
  **clear the screen**, and the session is shared between all your open windows,
  so each one of those wiped what everyone could see. The conversation itself was
  never lost — only the view of it.

  Nothing is sent to Claude any more. Resizing the window already tells the
  program its new size, which is what makes it re-draw; the extra nudge was never
  needed and is gone, along with the delayed ones on connect. Verified against
  Claude 2.1.260: resized from 120 columns to 64 and back, it re-draws itself at
  exactly the new width with nothing sent to it.

## [1.49.1] — 2026-09-04

### Fixed
- **Saved state can no longer be lost or half-written.** The add-on keeps two
  small files under `/data` — the chat-reliability window and today's spend — and
  wrote each of them by truncating the file and writing over it, with no ordering
  between writes. Two writes in flight at once interleaved into a document that
  could not be read back, and the next start then treated the whole history as
  missing: the reliability window reset to empty, and the day's recorded spend
  reset to zero. Writes are now ordered, and each one lands complete or not at
  all, so a restart mid-write — which is every add-on update — can no longer
  leave a partial file behind. On the old code, writes issued together regularly
  failed to leave the newest complete state on disk — sometimes an unreadable
  file, sometimes an older one, depending on the exact sizes involved.
- A state file that is present but damaged is now reported in the add-on log
  instead of being indistinguishable from a fresh install. Both still start from
  empty, as before; only one of them is normal.

## [1.49.0] — 2026-09-04

### Added
- **Chat health now says *when*, not just *what*.** `/api/status` trims its
  reliability window by count (the last 50 runs), so on an install where Assist is
  used a few times a day that window spans weeks — and nothing in the data let a
  consumer tell a failure from 30 seconds ago from one from three days ago. Each
  entry is now stamped with the time it happened, and the snapshot publishes the
  span: `last_failure_ts`, `window_from_ts` and `window_to_ts` (epoch
  milliseconds, `null` when unknown), plus two counts the rate cannot express
  because it is order-blind: `consecutive_ok` (successes since the last failure —
  proves a recovery by evidence rather than by a timer, since on a small window
  the failure *rate* stays high long after two clean runs have already followed
  the blip) and `consecutive_failed` (failures since the last success — makes a
  fresh outage visible immediately, instead of waiting for it to dilute a 50-run
  window enough to move the rate). The whole contract is now documented in the
  add-on's own documentation, under *Chat reliability*, rather than only in the
  consumer that reads it. The existing `recent` / `degraded` /
  `recovered` / `last_reason` fields are unchanged, so nothing that reads them
  needs to change. History written by an earlier version still loads; those
  entries simply report an unknown time rather than an invented one.

### Fixed
- **The reported window can no longer contradict itself.** Its two ends were read
  by position, which is only correct while the clock moves forwards; an NTP step
  backwards or a corrected hardware clock could publish a span that ended before
  it started, with the failure it named lying outside it. And a history file that
  had been damaged or hand-edited could be read as *invented* failures with
  unknown times — the one shape a consumer treats most conservatively, which
  would have held a health sensor red until 50 real chats pushed it out.
  Unreadable entries are now dropped rather than coerced.

## [1.48.1] — 2026-09-04

### Fixed
- **The companion chat can read your home again on Home Assistant 2026.9.**
  HA 2026.9 renamed the tool the chat uses to read state (`GetLiveContext` →
  `homeassistant__GetLiveContext`), and the add-on only ever allowed the old
  name. Because the chat session runs deny-by-default, the call was refused with
  no prompt: every question about the house came back as "access to the Home
  Assistant state tool was denied", which reads like a permissions or exposure
  problem and is neither. Writes (turning things on and off) were unaffected.
  The add-on no longer pins that name — it allows whatever the connected Home
  Assistant actually publishes, so the same build works on 2026.8 and 2026.9+,
  and survives the next rename without an update.
  ([#58](https://github.com/LayerTM/ClaudeInHA/issues/58))

### Changed
- A chat turn that only succeeded on a second attempt now says so in the audit
  log (`attempts=2 recovered=<reason>`). A tool call refused for a name mismatch
  is caught before it runs and named there too, instead of disappearing into an
  ordinary `status=200` line.

## [1.48.0] — 2026-09-01

### Fixed
- **Home Assistant with TLS on Core (or on a non-default port) now works.** The
  add-on assumed Core was reachable at `http://homeassistant:8123`. If you set
  `ssl_certificate` in the `http:` integration, port 8123 speaks HTTPS only, so
  every call from the add-on got an empty reply: the companion `claude_ha` Assist
  agent could not read or control anything, and camera snapshots silently
  returned no image. The address is now asked of the Supervisor, which keeps it in
  sync with Core's own HTTP config, so both the scheme and the port follow your
  install. Nothing to configure. On an ordinary install the derived address is
  byte-identical to the old one — a no-op.
  ([#47](https://github.com/LayerTM/ClaudeInHA/issues/47))

### Changed
- **The companion chat's Claude session no longer holds a Home Assistant token.**
  It used to read the long-lived token straight out of its MCP config. Calls to
  Core now go through a loopback relay inside the add-on that holds the token
  itself, so the spawned session only ever sees a per-boot token that is useless
  anywhere else. The relay accepts exactly two paths — the MCP endpoint and camera
  snapshots — refuses redirects, and only ever talks to the address derived from
  the Supervisor, never one from your configuration.
- `$HA_URL` (used by `ha-shot`, `hass-cli` and the bundled skills) is derived the
  same way instead of being hardcoded. Scripts should use `$HA_URL` rather than a
  literal address.
- The "HA MCP server did not connect" log line no longer blames the token first;
  it points at the resolved Core address as well.

## [1.47.3] — 2026-09-01

### Fixed
- **Custom `environment_vars` are applied again — and so are `init_commands` and
  `extra_args`.** A list option with a single entry was dropped entirely, and a
  list with several entries silently lost its last one. With one
  `environment_vars` entry set, nothing was exported and the log said nothing at
  all — no `Custom env:` line and no malformed-entry warning — so the option
  looked ignored rather than broken. `ha-notify` falling back to the HA bell
  instead of a configured `HA_NOTIFY_SERVICE` was the visible symptom.
  ([#51](https://github.com/LayerTM/ClaudeInHA/issues/51))

  The cause was the config reader, not the options: `bashio::config` ends in
  `printf "%s"` with no trailing newline, so the newline `jq` produced was
  stripped and `while IFS= read -r` discarded the final, unterminated line. All
  list options now read `/data/options.json` directly through one shared
  `config_list` helper, the same way `plugins` and `marketplaces` already did —
  which also removes a startup dependency on the Supervisor API, where a hiccup
  produced exactly the same silence. A test suite covers all three call sites
  and fails on the old behaviour.

## [1.47.2] — 2026-07-17

### Fixed
- **Less status-line flicker when a tab loses focus.** With the same session open
  in more than one browser, tmux was forwarding every focus-in/out to Claude's
  terminal UI, and each one made it repaint — most noticeable as the bottom bar
  flickering right after a tab lost focus. tmux now runs with `focus-events off`,
  which removes that repaint trigger. (This does not yet address the separate
  flicker from two differently-sized viewers negotiating the terminal size — that
  needs a bigger change still in design.)

## [1.47.1] — 2026-07-17

### Fixed
- **Keystrokes typed during a reconnect are no longer lost.** If the WebSocket
  dropped (a network blip, or the reconnect back-off), anything you typed under
  the "Reconnecting…" overlay silently vanished. Input is now queued and
  flushed, in order, the moment the socket reopens — the session is the same one
  on the server, so nothing is dropped.
- **A shell tab you exit now disappears from the tab bar on its own.** Closing a
  shell with `exit` or Ctrl+D destroyed the tmux window server-side, but the tab
  lingered (and clicking it did nothing) until an unrelated refresh. The server
  now notices window changes and updates every open console within ~2s.

### Changed
- **Truecolor is advertised to programs** via `COLORTERM=truecolor`, so TUIs that
  gate 24-bit colour on it (rather than the `TERM` string) use the full palette
  the console already carries.

## [1.47.0] — 2026-07-17

### Added
- **Multi-line prompts in the console.** **Shift+Enter** (and **Option/Alt+Enter**
  or **Ctrl+Enter**) now inserts a new line in Claude's prompt instead of sending;
  plain **Enter** still sends. Before, every Enter variant submitted, so there was
  no way to compose a multi-line message — now the web console behaves like a local
  terminal set up with `claude`'s `/terminal-setup`. Phones get a dedicated **⇧⏎**
  key on the key bar for the same thing.

### Fixed
- **The find bar now closes when you switch tabs**, so its scrollback highlights
  don't linger over a different tab's buffer.

### Added
- **Active-alert badge on the 🔔 button.** When deterministic proactive alerts are
  firing (a leak, a low battery, a door left open at night…), the bell now carries
  a small count badge so you can see there's something to look at without opening
  the menu — and it turns red the moment any active alert is critical. It refreshes
  on its own about once a minute and whenever you open the alerts menu.
- **Your own quick prompts.** A new `quick_prompts` add-on option takes a list of
  strings; each one shows up as a button under *Your prompts* in the 💡 menu.
  Tapping it inserts the text into the console for you to review and send — it never
  auto-runs, exactly like the built-in prompts.

## [1.46.4] — 2026-07-16

### Fixed
- **Status line renders full-width right after the console opens — the reliable
  fix.** Claude renders its status line once and caches it, refreshing only
  slowly, so if it drew it before the terminal reached the browser's width the
  bottom bar stayed truncated for a couple of minutes. The console now nudges
  Claude to redraw (Ctrl+L) a few times just after a session opens — and after a
  window resize — which forces it to re-render the status line at the real width
  immediately (input and scrollback are untouched). The 1.46.1–1.46.3 changes
  narrowed the startup race but couldn't fully close it; this closes it.

## [1.46.3] — 2026-07-16

### Fixed
- **Status line really is full-width from the first paint now.** 1.46.2 had Claude
  wait for the browser before starting, but the terminal session was still *born*
  at the 80-column default and only resized a beat later — so Claude's first render
  (and its cached status line) could still land at 80. The persistent terminal
  session is now created at the browser's real width to begin with, so the status
  line is correct from the very first paint.

## [1.46.2] — 2026-07-16

### Fixed
- **Status line is full-width the moment the console opens — no more couple-minute
  truncated stretch after a restart.** 1.46.1 fixed how the width is detected, but
  Claude still drew its *first* status line at the terminal's 80-column startup
  default (before the browser had sized the terminal) and only refreshed minutes
  later. The Claude session now waits for the browser to attach — so the terminal
  already carries the real width — before it starts, so the status line is correct
  from the very first render.

## [1.46.1] — 2026-07-16

### Fixed
- **Bottom status line no longer renders truncated.** After the Node 26 refresh
  (1.46.0), the status line at the bottom of the console could show cut off at
  ~80 columns — *Model: … | Thinking: …* trailing off in ellipses — even on a
  wide window. The status-line tool's own terminal-width detection is unreliable
  when Claude Code spawns it (piped output, no `COLUMNS`), so it fell back to 80.
  It now reads the true pane width from tmux, so the full status line shows again
  and tracks the window as you resize.

## [1.46.0] — 2026-07-16

### Changed
- **Everything updated to the latest.** The add-on now runs on **Node 26** (up from Node 24) on the
  current Home Assistant base image, with the bundled tooling (Playwright MCP, ccstatusline) and the
  console's build/type dependencies refreshed to their newest releases. Verified end-to-end with a
  full image build — including the native terminal backend recompiled and pty-spawn-tested on Node 26.
  No behaviour change; this is a keep-current maintenance refresh.

## [1.45.0] — 2026-07-16

### Changed
- **Clearer reconnecting screen.** When the console briefly loses its connection (phone sleeps, Wi-Fi
  blips), the "Reconnecting…" overlay now shows a spinner so it's obviously working — not frozen —
  and a **Reconnect now** button so you can retry immediately instead of waiting out the back-off. If
  an outage drags on, the message softens to "Still trying to reconnect…" so it never reads as stuck.
  (Automatic reconnection already worked; this just makes the state obvious and gives you a manual
  nudge.)

## [1.44.0] — 2026-07-16

### Added
- **Alerts & notifications at a glance (🔔).** A new 🔔 button in the toolbar shows, in one place:
  whether proactive alerts are on (and how often they run), any **currently-active** alerts (a water
  leak, a low battery, a door left open at night — criticals stand out in red), and the messages
  sitting in your Home Assistant notification bell (where Claude posts by default). Read-only — it
  just surfaces what's already happening, so you can see it without leaving the console.

## [1.43.1] — 2026-07-16

### Fixed
- **New console features work immediately after an update — no stale-cache glitches.** The console
  page reloads fresh every time (since 1.41.1), but its scripts and styles were still cached for an
  hour, so right after an update a fresh page could load against an *old* cached script — leaving new
  buttons dead or the layout broken until the cache expired (or you hard-refreshed). Scripts and
  styles are now stamped with the add-on version, so every update loads a matching, fresh set right
  away while unchanged versions still load instantly from cache. (This is what made the new 💡 quick
  prompts appear unresponsive right after 1.43.0 on an already-open console.)

## [1.43.0] — 2026-07-16

### Added
- **Quick prompts (💡).** A new 💡 button in the toolbar drops down a short list of ready-made
  prompts — *What changed today?*, *Check my dashboard*, *Check config health*, *Offline / low
  battery?*, *Recent log errors* — for one-tap common questions (handy on a phone). Tapping one
  **inserts** the prompt into the console without sending it, so you can review or tweak it and press
  Enter yourself. Nothing ever runs automatically.

## [1.42.0] — 2026-07-16

### Added
- **Search the terminal.** Press Cmd+F (or Ctrl+Shift+F), or the 🔍 button, to find text anywhere
  in the scrollback — jump between matches with Enter / Shift+Enter, with every match highlighted
  and the current one picked out in terracotta. A live counter shows your position (e.g. "3 / 17").
  Esc closes it. On phones, tap 🔍 on the key bar. (Plain Ctrl+F stays with the shell — it's
  forward-char in the shell and page-forward in less/vim.)

## [1.41.1] — 2026-07-16

### Fixed
- **The console no longer gets stuck on an endless spinner (or downloads its own page as a file) in
  Safari.** The add-on used to let the browser cache its console page for an hour. After a Home
  Assistant restart, Safari/WebKit could replay that cached page in a broken way and download it
  instead of showing it — leaving a blank panel that spun forever, and a plain page reload wouldn't
  fix it (it kept using the bad cached copy). The console page is now served un-cached, so it always
  loads fresh and this can't get stuck again. (Chrome was unaffected; other browsers benefit too.)

## [1.41.0] — 2026-07-13

### Added
- **Room humidity alerts.** Proactive alerts can now warn you when a humidity sensor drifts out of
  band — turn on `alert_humidity_enabled` and set `alert_humidity_low` (25%) / `alert_humidity_high`
  (70%) to catch a damp bathroom or cellar, or an over-dry room. Non-critical, held back during quiet
  hours like the other value checks.

### Changed
- **Temperature alerts can be scoped to specific sensors.** New `alert_temp_entities` — list just your
  room temperature sensors and the check ignores everything else, so device temperatures (a NAS or
  switch CPU happily running at 45–75°) no longer trigger false *Temperature out of range* alerts.
  Leave the list empty to keep checking every temperature sensor as before.

## [1.40.1] — 2026-07-13

### Fixed
- **Mouse-wheel scrolling works again.** 1.40.0 inadvertently traded it away; this restores
  scrolling back through the terminal's history with the wheel.
- **Select-to-copy no longer steals keyboard focus** — after copying a selection, the terminal stays
  focused so your next keystroke still goes to the shell.

### Changed
- **Copy a selection reliably, even over plain HTTP.** Hold a modifier and drag to select —
  **Option+drag on macOS**, **Shift+drag on Windows/Linux** — or copy the current selection with
  **Cmd+C** / **Ctrl+Shift+C** / **Ctrl+Insert**, and it goes straight to the clipboard, where before
  it could only reach the 📥 tray. A line that wraps onto several rows copies as one line. A plain
  drag (no modifier) still routes to the tray. On a phone, use the ⧉ menu to copy the visible
  screen / recent output / full history — no selection needed.

## [1.40.0] — 2026-07-13

### Changed
- **Copying from the console now works like a local terminal.** Select text with the mouse and it
  copies straight to your clipboard — reliably, even over plain HTTP, where before a selection could
  only reach the 📥 tray. A long line that wraps onto several rows copies as a single line. You can
  also copy the selection from the keyboard with **Cmd+C** (or **Ctrl+Shift+C**); plain Ctrl+C still
  interrupts the running program as usual.
  - Trade-off: mouse clicks *inside* full-screen terminal apps (htop, a mouse-driven editor) are no
    longer forwarded to them. Mouse-wheel scrolling and everything else are unchanged.

## [1.39.0] — 2026-07-12

### Added
- The proactive-alerts status is now published on the local status API, so the companion Home
  Assistant integration can offer an "active home alerts" sensor (with per-alert details) your own
  automations can react to. No effect if proactive alerts are off.

## [1.38.0] — 2026-07-12

### Added
- **Right-click Copy / Paste in the console.** Right-clicking the terminal now opens a small
  Copy selection / Paste menu instead of the browser's own back/reload/inspect menu — the console
  feels like a real terminal, not a web page. Paste uses the same clipboard handling (and manual
  fallback) as the 📋 button.
- **Visible + background bell.** When the terminal rings its bell (for example when Claude is
  waiting on a prompt), the console briefly flashes. If the tab is in the background you also get a
  notification and a 🔔 marker in the tab title, so you don't miss it.
- **Bigger on-screen key bar for phones.** The mobile key bar gains sticky **Ctrl** and **Alt**
  keys — tap one, then the next key (from the on-screen keyboard or the bar) is sent with that
  modifier, so you can finally do Ctrl+D, Ctrl+R, Ctrl+L, Alt+B and friends without a physical
  keyboard. It also adds **Home**, **End**, **PgUp** and **PgDn** buttons. The bar scrolls
  sideways when it runs out of room.

## [1.37.0] — 2026-07-12

### Added
- **Two new proactive alerts: high CO2 and a watched device going offline.** The deterministic
  alerts loop (no Claude, no plan usage, no prompt-injection surface) now also watches for:
  - **High CO2** (`alert_co2_above`, default 1400 ppm; 0 = off) — any `carbon_dioxide` sensor
    reading above the threshold, so you're told when a room's air needs freshening. Non-critical,
    so it respects quiet hours.
  - **A watched device or your internet gateway going offline** (`alert_offline`, on by default) —
    any entity you list in `alert_offline_entities` that reports `unavailable`/`unknown`, or (for a
    `device_tracker`) `not_home`, is flagged as down. This is **critical** and always sent, even
    during quiet hours. It defaults to watching your internet gateway
    (`device_tracker.ucg_fiber`), so "the router/internet is down" is caught out of the box — add
    any critical device (a NAS, a camera, a second router) to the list to watch it too.
  Both dedupe like the existing alerts: you're notified only when something *newly* goes wrong, and
  it can alert again once the problem clears and returns.

## [1.36.2] — 2026-07-10

### Changed
- **Chat-drafted automations now target your specific devices, not a whole area.** When Claude
  drafts (or edits) an automation, it lists the exact devices the rule should act on instead of a
  whole area, room, or floor. The automation stays scoped to just those devices and won't silently
  start controlling other devices later added to the same area. Drafting only — nothing runs until
  you confirm.

## [1.36.1] — 2026-07-10

### Documentation
- **Documented managing automations by chatting.** The companion-integration section now explains
  that you can create, edit, and delete automations in plain language through Assist, with the
  built-in confirmation and the safe-service checks that guard what a chat-created automation may
  do. Docs-only.

## [1.36.0] — 2026-07-10

### Added
- **Edit an existing automation from chat.** You can now ask Claude to change an automation you
  already have — not just create a new one. When the companion integration sends the automation's
  current configuration along with your request, Claude modifies that automation and returns the
  **full updated configuration** for you to confirm, keeping every trigger, condition, and action
  you didn't ask to change untouched. As before, nothing is saved until you confirm, and the
  integration re-validates the result before writing it. Ordinary chats and new-automation drafting
  are unaffected.

## [1.35.1] — 2026-07-09

### Housekeeping
- Reworded changelog entries and code comments in plain, user-facing terms for clarity. No
  functional change.

## [1.35.0] — 2026-07-09

### Added
- **Proactive anomaly alerts — deterministic, no plan usage.** A new opt-in background
  loop (`proactive_alerts: true`) watches your Home Assistant states and notifies you the moment
  something looks wrong. Unlike proactive monitoring and the morning digest, it makes **no Claude
  call and spends no plan usage** — it is pure bash + jq applying fixed rules every
  `proactive_alerts_interval_minutes` (default 15), so there is no prompt-injection surface.
  Detects: a **water leak** (`alert_water_leak`, critical — always sent), a **door/window/garage
  open at night** (`alert_open_at_night`, within `alert_night_start`–`alert_night_end`, default
  23:00–06:00), a **low battery** (`alert_battery_below`, default 15%; 0 = off), and a
  **temperature out of band** (`alert_temp_enabled`, off by default; `alert_temp_low` 5 /
  `alert_temp_high` 45). Alerts **dedupe** — you're notified only when an entity *newly* enters an
  anomaly (remembered in `/data/alerts-state.json`, dropped when it clears, so a still-open door
  doesn't re-notify every cycle). **Quiet hours** (`alert_quiet_hours`, e.g. `22:00-07:00`) hold
  back non-critical alerts while always sending critical water-leak ones. All new anomalies in a
  cycle are batched into one *Claude · Home alert* notification (set `HA_NOTIFY_SERVICE` to reach
  your phone). Off by default.

## [1.34.1] — 2026-07-09

### Documentation
- **Documented the companion chat's model options.** The Prompt API section now explains
  `chat_model` (a separate, optionally faster/cheaper model for the companion chat) and
  `chat_model_voice` (an even faster model for short spoken voice turns), plus that replies are
  written in your Home Assistant language and voice replies are kept to one spoken-friendly
  sentence. Docs-only.

## [1.34.0] — 2026-07-09

### Fixed
- **Automation drafting now reliably returns the config, not just a prose promise.** Live
  testing showed the model would answer "here's a draft automation, confirm to create it" while
  leaving the structured `automation` field empty — because the field was optional, so the model
  treated describing it in `text` as sufficient. The field is now **required and nullable**
  (mirroring `proposal`), so the model must explicitly emit the config object or `null` on every
  read, and the system prompt now insists the full config go in `automation` (never only in
  prose) and to call `GetLiveContext` for real entity ids first when the rule references devices.
  `null` is still dropped from the response, so ordinary turns are unchanged.

## [1.33.1] — 2026-07-09

### Fixed
- **Automation drafting is scoped to NEW automations only, so a "modify" request can't
  create a duplicate.** The draft has no way to reference an existing automation's id, and the
  commit assigns a fresh id — so a "change my existing automation" request would have been
  committed as a second, duplicate automation. The model is now told to draft only for creating
  a new automation and to answer plainly that editing an existing one isn't supported yet
  (a future enhancement that needs an id in the contract). No API change; the feature is not yet
  user-visible (the companion integration's commit step is still in progress), so no behaviour
  regresses.

## [1.33.0] — 2026-07-09

### Added
- **Draft a Home Assistant automation from plain language.** Ask the companion
  chat/Assist to "create an automation that turns on the living-room lights when I get home in
  the evening" and Claude now drafts a real HA automation config (`alias` / `triggers` /
  `conditions` / `actions`) and returns it in a new, optional `automation` field on the read
  response — alongside a short plain-language summary in `text`. **The add-on never commits it:**
  the draft is for the companion integration to show for confirmation and then write in-process
  using Home Assistant's own automation validator (a later step). The field is additive and
  absent on every non-automation turn (old integrations simply ignore it), the drafted config is
  structurally validated and size-capped before it leaves the add-on, and it is deep-redacted
  exactly like a `proposal`. The audit line flags a drafting turn with `automation=draft`. No
  breaking API change.

### Security
- **Deeply-nested structured output can no longer slip a secret past the redactor.** The
  response redactor walks structured fields to a bounded depth; beyond that depth it used to
  return the sub-tree unredacted. An automation draft's `choose`/`repeat`/`sequence` blocks can
  nest past that depth while staying under the size cap, so the depth limit now falls back to
  whole-blob string redaction (depth-independent) instead of returning raw — closing the leak
  for the new `automation` field and hardening `proposal` and any future nested field too.

## [1.32.0] — 2026-07-09

### Added
- **Audit logs the resolved model (`model=…`).** Every `/api/prompt` audit line now records
  which Claude model actually served the turn, right next to `surface=`. This closes the
  observability loop on `chat_model_voice` (1.31.0): a voice turn is now verifiable in
  production as having run the faster voice model (`model=<voice model>`), while a text turn
  shows the normal chat model (`model=default` when no override is set). The value is a config
  string, never prompt content, and is sanitized before logging. No API contract change.

## [1.31.0] — 2026-07-09

### Added
- **Optional faster model for voice replies (`chat_model_voice`).** Spoken (voice) Assist
  turns are short — the voice brevity directive keeps them to one sentence — so latency
  matters more there than raw capability. A new option points voice turns at a quicker,
  cheaper model (e.g. `claude-haiku-4-5-20251001`) for near-instant spoken answers, while text
  chat and the console keep their own models. The add-on uses it whenever the request carries
  `surface: "voice"` (voice reads and voice-confirmed writes); empty → voice uses the normal
  Chat Model, so nothing changes unless you set it. Translated (EN/UK/PL).

## [1.30.0] — 2026-07-09

### Fixed
- **No more bogus "MCP Server unreachable" repair when chat can actually see the home.**
  `/api/status.ha_mcp_connected` was derived from each read's `system/init` snapshot, so a chat
  turn that didn't need HA state (a greeting, a fun fact) right after a restart — while the
  `mcp_server` was still connecting — flipped the signal to false even though `GetLiveContext`
  then worked fine (observed live: a correct bedroom temperature was answered, yet
  `ha_mcp_connected=false`). The companion integration turned that into a scary "MCP
  missing/unreachable" repair. Now the signal only moves on **real evidence**: an `mcp__ha__*`
  tool result that came back OK (connected) or errored (unreachable); a read that never touched
  MCP leaves the last known value, and init-connected remains a positive signal. No contract
  change (`ha_mcp_connected` shape is unchanged).

## [1.29.0] — 2026-07-09

### Fixed
- **The audit no longer logs a false `mcp=FAILED` when Home Assistant state was actually read.**
  The `mcp=` health field was computed only from the `system/init` snapshot, so if the `ha` MCP
  server was still connecting at init — common for a few seconds after a restart — it read as
  failed even when `GetLiveContext` then ran and returned real state (observed live: a correct
  kitchen temperature was answered, yet `mcp=FAILED` was logged). It now counts MCP failed only
  if init showed it disconnected **and** no `mcp__ha__*` tool was actually used in the run — a
  used HA tool proves the server was reachable. This also corrects the same signal where it
  feeds `ha_mcp_connected` on `/api/status` (the companion integration's health check).

## [1.28.0] — 2026-07-09

### Added
- **Optional `surface` hint on `/api/prompt` for concise spoken replies.** Now that voice
  (STT/TTS) is a first-class surface, a request may set `surface: "voice"` — the add-on then
  appends a directive telling the model the reply will be spoken aloud, so it keeps the answer
  to one short, natural, TTS-friendly sentence (no markdown, lists, code, or URLs, which sound
  like noise when read aloud). Absent or `"text"` keeps today's behavior (backward compatible);
  an invalid value is rejected. The audit logs `surface=`. Read-mode only. The companion
  integration sends `"voice"` for voice turns.

## [1.27.0] — 2026-07-09

### Changed
- **`/ha-voice` skill rewritten to match the real, verified setup.** The guide was written
  before the voice pipeline was actually built on a live system; it wrongly told you to
  hard-pin Whisper to one language and to set things up per language. Corrected from a real
  run: install Whisper (model `small-int8`, **Language `auto`**, task `transcribe`) and Piper
  **once** — a single pair of engines serves **all** languages, because each Assist assistant
  carries its own language (passed to the engines per request) and Piper downloads the
  requested voice on demand. Create one assistant per language, conversation agent
  **"Claude Code"**, and pick a `(high)` Piper voice (Ukrainian has good high voices — the old
  "low quality" caveat is dropped). Wyoming discovery (Devices & services → Add) and the
  mic-verify step are clarified.

## [1.26.0] — 2026-07-09

### Added
- **The audit now records `langdir=` — the exact language the model was told to answer in
 .** The audit already logged `lang=` (the *notice* code, normalized to the handful of
  languages the server-authored strings are translated into, with an `en` fallback), so a
  request in a language outside that set logged `lang=en` and hid the real language. It now
  also logs `langdir=<tag>` — the validated BCP-47 tag threaded into the model's system
  prompt (1.24.0), or `-` when absent/malformed — so the log shows the language the reply
  actually followed, even for languages the notices don't cover. Both fields come from one
  shared validator, so the log can never drift from the directive.

## [1.25.0] — 2026-07-09

### Added
- **Server-authored notices are localized in more languages.** The two strings
  the add-on itself authors — the "couldn't finish" degrade apology and the daily-budget
  notice — were only translated for English, Ukrainian and Polish, so any other Home
  Assistant language got the English text. They now also cover **German, French, Spanish,
  Italian, Portuguese and Dutch**, with English as the fallback. The supported-language
  set is derived from the notice table itself, so the two can never drift. Additive and
  backward compatible — an absent or unknown language still falls back to English. (The
  model's own answers already follow the user's language for any language since 1.24.0;
  this widens the few strings the server must author itself when the model can't run.)

## [1.24.0] — 2026-07-09

### Fixed
- **Claude now answers chat in the user's own language, reliably.** The `language`
  hint on `/api/prompt` was only used for the two server-authored notices (degrade /
  budget) — it never reached the model, and the read/write system prompts carry no
  language directive, so on short or ambiguous turns the reply could drift to
  English. The raw Home Assistant conversation language is now threaded into the
  Claude invocation and appended to the system prompt as an explicit directive, so
  replies follow the user's HA language for **any** language — not just the three the
  server notices are translated into. The tag is strictly validated (a well-formed
  BCP-47 language subtag) before use, so an untrusted client can never inject
  instructions through it; an absent or malformed language keeps the prior behaviour.
  No API contract change (`language` has been accepted since 1.19.0).

## [1.23.0] — 2026-07-05

### Added
- **Chat budget spend and the `chat_health` window now survive add-on restarts.**
  Both were in-memory and reset on every restart/update, so the budget sensor and the
  chat-health history started from scratch each time. They now persist to small
  best-effort `0600` JSON files under `/data` (`claude-prompt/budget.json`,
  `claude-prompt/chat-health.json`): loaded once at startup, written on change. The
  daily budget still resets on the UTC day rollover; a corrupt or absent file simply
  reads back as an empty state and never breaks the chat.

## [1.22.0] — 2026-07-05

### Changed
- **`chat_health` now reflects the user's experience, not the raw envelope.** A
  streaming read that already delivered its answer to the user and then hit a
  late/transient model-error is counted as **recovered** (an absorbed transient),
  not **degraded** — so the companion integration's soft "chat degraded" indicator
  no longer trips on a turn where the user actually got a full answer. A turn where
  the user gets only the apology (no content streamed) still counts as degraded. The
  audit line is unchanged (it still records the raw `200-degraded reason=`).

## [1.21.0] — 2026-07-05

### Added
- **`/api/status` now reports `prompt_timeout_ms` and `budget`.** `prompt_timeout_ms`
  is the add-on's per-request wall-clock ceiling, so the companion integration can
  pair its own request timeout dynamically. `budget: { limit, spent }` is the daily
  chat-spend cap (limit `0` = unlimited) for a budget sensor. Two distinct additive
  fields — a TIME and a dollar amount, deliberately not conflated.
- **The audit log records the request `language`** (`lang=…` on each prompt line):
  end-to-end confirmation of the localized-notice path (1.19.0) sitting right next to
  the existing `img=` camera-vision marker.

## [1.20.0] — 2026-07-05

### Added
- **`/api/status` now reports `chat_health`.** A rolling summary of recent chat
  reads — `{ recent, degraded, recovered, last_reason }` — so the companion
  integration can surface a soft health signal ("chat degraded N of the last M;
  last reason …") as a sensor attribute. `last_reason` is a **token only** (from
  the internal reason enum, e.g. `model-error` / `timeout` / `no-result`), never
  prompt content; `recovered` counts reads a retry silently rescued. In-memory,
  additive, capped ring — no new storage, no contract break.

## [1.19.0] — 2026-07-05

### Added
- **Server-authored notices are localized.** The two strings the add-on itself
  writes — the graceful-degrade apology and the daily-budget notice — now follow
  a `language` hint on `/api/prompt` (the companion integration forwards the Home
  Assistant conversation language, e.g. `uk` / `en` / `pl`). Supported: English,
  Ukrainian, Polish; anything else falls back to English. Additive and backward
  compatible — an absent `language` keeps the English wording. (The model's own
  answers were already in the user's language; this closes the gap for the few
  messages the server authors itself.)

## [1.18.0] — 2026-07-05

### Fixed
- **A chat read no longer dies with a bare 500 on a transient generation
  error.** Some reads intermittently failed during the model's final answer
  generation (an upstream/API blip — not a tool loop, not a timeout) and
  surfaced as an empty, broken chat. Such a read is now **retried once** (the
  identical prompt commonly succeeds), and if it still fails it **degrades to a
  friendly message** (`200`, with `"degraded": true`) instead of a `500`, so the
  conversation never simply vanishes. A camera-vision read (its snapshot is
  single-use) and a stream that already shipped text are not retried. A
  **write** is never retried or degraded — a state-changing action still fails
  honestly with `500`.
- A deterministic max-turns exhaustion (`error_max_turns`) is now classified
  apart from a transient error and is **not** retried (a retry would only burn
  tokens without any chance of recovering).
- A **streaming** read now always terminates with a `done` line (a friendly one
  when it failed or timed out), never a `{"type":"error"}` line — so a failed
  streaming read degrades gracefully on the primary path instead of breaking the
  consumer.
- The **total** wall-clock of a read (including its one retry) stays within a
  single timeout budget: the retry runs on the *remaining* budget, not a fresh
  one, and only fires when enough budget is left. So the whole request is bounded
  by `CLAUDE_PROMPT_TIMEOUT_MS` (default 120s), which a client can pair its own
  request timeout against (set it comfortably above that one number).

### Changed
- **Failed runs are now self-diagnosing in the audit log.** The error path
  previously dropped the turn count, tools and reason, so a `500` audit line
  explained nothing. It now records `reason=`, `attempts=`, `turns=`, `tools=`
  and `cost=`. Every attempt's real API cost — including a failed or degraded
  read — is billed against the daily budget (previously only the final
  successful attempt was counted).

## [1.17.0] — 2026-07-04

### Changed
- **Streaming chat is now NDJSON** (`application/x-ndjson`) instead of SSE, to
  match the companion integration's consumer (a plain line reader feeding Home
  Assistant's streaming chat log). One JSON object per line: `{"type":"delta",
  "text":"…"}` chunks as the reply generates, then exactly one `{"type":"done",
  "text":…,"proposal":…,"tools_used":…,"truncated":…}`, or `{"type":"error",
  "error":"…"}` on a mid-stream failure. Same guarantees as before: every chunk
  is redacted, a rolling safety window prevents a secret split across chunks from
  leaking, and `done` carries the authoritative payload. Pre-run rejections
  (`400/401/429/503`, and the budget message as `200`) remain plain JSON, so a
  client distinguishes them by `Content-Type`. (The 1.16.0 SSE shape had no
  consumers yet, so this is a clean pre-adoption switch.)

### Added
- **Camera snapshots are downscaled before Claude sees them.** A snapshot is
  now resized to at most ~1024px on the long edge and re-encoded JPEG (via the
  bundled ImageMagick) before the scoped `Read`, so a multi-megapixel camera
  frame no longer blows up vision token cost. Best-effort: if the tool is
  unavailable the original image is used unchanged. The 0600 temp file is still
  deleted immediately after the call.

## [1.16.0] — 2026-07-04

### Added
- **Streaming chat replies (add-on side).** `POST /api/prompt` (read mode) now
  accepts `"stream": true` and answers as Server-Sent Events — the reply text
  arrives in `data: {"delta": "…"}` chunks as Claude writes it, followed by one
  authoritative `event: result` carrying the full redacted text, proposal and
  tools used. So the chat can show words appearing live instead of a spinner, and
  the companion integration still gets the exact same final payload it does today.
  Security is unchanged: every chunk is redacted before it leaves the add-on, and
  a rolling safety window holds back the trailing characters so a secret split
  across chunks can never slip out mid-stream. Degrades gracefully — if the CLI
  emits no partial events, the client simply receives the final `result`. Errors
  and timeouts surface as an `event: error`. Streaming is read-only; write mode is
  unchanged.

### Added
- **Camera vision in chat (add-on side).** `POST /api/prompt` (read mode) now
  accepts an optional `image_entity` (a `camera.*` entity). When set, the add-on
  fetches that camera's current snapshot and lets Claude actually SEE it — so
  "is someone at the door?" or "is the garage closed?" can be answered visually.
  Security: the snapshot is fetched with the restricted chat HA token, written to
  a `0600` temp file that is deleted immediately after the call, and Claude is
  granted a path-scoped `Read` of only that one file (no broader filesystem
  access). `claude -p` has no native image input, so this scoped-Read is the
  supported path. The companion integration must only pass cameras the user has
  exposed to Assist, and add the "which camera / is this a visual question"
  resolution — that half comes next.

## [1.14.0] — 2026-07-04

### Added
- **`/api/status` now reports `ha_mcp_connected`** — whether the most recent chat
  read actually reached the Home Assistant MCP server, not just whether it is
  configured. This lets the companion integration's health check tell "configured
  but not connecting" (e.g. the *Model Context Protocol Server* integration isn't
  installed, or nothing is exposed to Assist) apart from a healthy chat, and point
  the user at the exact fix.

## [1.13.0] — 2026-07-04

### Added
- **`/ha-voice` skill — talk to Claude by voice in your language.** A new console
  skill that sets up a fully local voice pipeline — Whisper (speech-to-text,
  multilingual incl. Ukrainian & Polish) + Piper (text-to-speech) + Claude as the
  conversation agent — so you can speak to Claude via Assist in Ukrainian, Polish,
  or another language Home Assistant's English default doesn't offer. Ask the
  console "set up Ukrainian voice" and it installs/configures the Whisper & Piper
  add-ons and walks you through the one-click pipeline. (The chat already
  understands every language in text; this fills the speech-in / speech-out gap.)

## [1.12.0] — 2026-07-04

### Added
- **Morning digest.** A new *Morning Digest Time* (`daily_digest_time`, e.g.
  `08:00`) option: once a day Claude sends one short, friendly briefing — today's
  weather plus a gentle heads-up about anything worth noting (lights left on
  overnight, a door left open, low batteries) — via `ha-notify` (HA bell, or your
  phone if `HA_NOTIFY_SERVICE` is set). Same injection-safe posture as the
  proactive monitor: the home snapshot is untrusted data and Claude runs with no
  tools and no Home Assistant credentials. Leave empty to disable.

## [1.11.0] — 2026-07-04

### Added
- **Separate chat model.** A new *Chat Model* (`chat_model`) option lets the
  companion chat use its own model — e.g. a faster, cheaper one for snappy Assist
  replies — while the console keeps its own. Falls back to the Model Override,
  then the Claude default.
- **Daily chat budget.** A new *Chat Daily Budget (USD)* (`chat_daily_budget_usd`)
  option caps how much the companion chat may spend per day; when reached, the
  chat politely pauses until the next day — a guard against a runaway automation
  or heavy use draining your plan. The console is unaffected. Set 0 to disable.

## [1.10.0] — 2026-07-04

### Changed
- **Promoted to stable** (`stage: stable`). The companion chat — via the `claude_ha`
  Home Assistant integration — is now verified end-to-end on real Home Assistant:
  ask about your home in Assist (any device), it holds multi-turn context, and it
  can act — safe everyday actions (lights, media, fans, scenes) run immediately,
  while consequential ones (locks, covers, alarms, network/router/access-point or
  device-configuration controls, firmware updates, …) are held for a one-tap
  confirmation. Criticality is judged per entity from live metadata, not by a blunt
  per-domain rule. The console, safety net, image tools and skills that shipped in
  the 1.x line remain unchanged.

## [1.9.1] — 2026-07-04

### Fixed
- **Safe actions were always held for confirmation instead of running immediately.**
  The per-action `risk` tag was optional in the structured-output schema, so the model
  routinely omitted it and it safely defaulted to "sensitive" — which meant even
  trivially safe requests (turn on a fan, a light, a TV) were always confirmed, and the
  companion integration's auto-execute path effectively never fired. Made `risk`
  required so every proposed action is classified, and rebalanced the rubric so ordinary
  reversible household actions (lights, media, fans, air purifiers, scenes, comfort) are
  tagged "low" confidently. Anything genuinely consequential stays "sensitive", and the
  integration's metadata-aware classifier remains the real gate for critical entities.

## [1.9.0] — 2026-07-04

### Added
- **The chat remembers the conversation now.** Follow-ups work — ask "what's the
  kitchen temperature?" then "and the bedroom?" and Claude keeps the thread. The
  add-on holds a short, bounded per-conversation history (keyed by the conversation
  id Home Assistant already sends) and feeds the recent turns back as context, so
  no change is needed on the integration side. Each Claude run itself stays
  stateless and read-only; the history is capped per conversation, expires when
  idle (~30 min), evicts oldest conversations under load, and stores only the
  already-redacted reply text.

## [1.8.0] — 2026-07-04

### Added
- **Groundwork for hybrid chat actions — act on the safe stuff, confirm the
  important stuff, judged by real risk (not a blunt per-domain rule).** The prompt
  API now assesses each proposed action so the companion `claude_ha` integration
  can run low-risk actions immediately and only ask before consequential ones.
  - Read proposals tag each intent with `risk` (`low`/`sensitive`) from a rubric:
    locks, doors, gates, garage, covers, alarms, or any network/router/access-point
    or device-configuration control (reboot, firmware/OS update, PoE), or anything
    hard to undo → `sensitive`; lights, TV/media, fans, air purifier, scenes → `low`;
    when unsure → `sensitive`. It's a hint (untrusted model output), never the sole gate.
  - Write requests accept `confirmation: "auto" | "confirmed"` (default `confirmed`,
    fully backward-compatible). An `auto` (unconfirmed) write is refused with `403`
    if it targets an inherently critical domain (locks, covers, alarms, valves, water
    heaters, mowers, firmware updates, sirens, garage doors) — a boundary backstop
    underneath the integration's own metadata-aware classifier.
  - Nothing changes for the current chat until the integration adopts these fields;
    the fine-grained "which specific switch is the router" classification lives in
    the integration (it has the entity/device registry).

## [1.7.4] — 2026-07-03

### Fixed
- **Chat still answered "None" for anything beyond a trivial question.** Root cause,
  found by reproducing the exact call against live Home Assistant: the model kept
  calling the `GetLiveContext` tool with a malformed, unquoted-JSON filter
  (`{"domain": sensor}`) and never self-corrected, looping on the identical bad call
  until it exhausted the turn budget — so the run errored and the chat showed
  nothing. Trivial questions happened to answer in two turns; anything needing more
  (e.g. "which room is warmest?") looped. Fixed by instructing the read session to
  call `GetLiveContext` exactly once with an empty arguments object `{}` (all of its
  filters are optional) and answer from the full result. Verified live: the same
  query now succeeds in 3 turns with the correct answer, instead of erroring after 20.
  (The 1.7.3 turn-limit raise remains as a safety ceiling, but this prompt constraint
  is the real fix.)

## [1.7.3] — 2026-07-03

### Fixed
- **Chat answered "None" on the first real run.** With the MCP endpoint fixed in
  1.7.2 the Home Assistant `ha` server now connects (verified live), but the read
  tool (`GetLiveContext`) sometimes gets malformed tool-call JSON from the model
  and only recovers after several retries. The prompt server's 8-turn ceiling cut
  that recovery off mid-flight, so the run errored ("claude reported an error")
  and the chat showed nothing. Raised the per-run turn ceiling to 20 (the 120-second
  wall-clock timeout remains the real runaway bound) and steer the model toward a
  single `GetLiveContext` call with strictly-valid-JSON arguments — so chats now
  answer on the first try, faster and cheaper.

## [1.7.2] — 2026-07-03

### Fixed
- **Chat (the `claude_ha` integration) could not read Home Assistant.** The
  prompt server pointed its Home Assistant MCP connection at a non-existent
  endpoint (`/mcp_server/mcp`, which returns 404), so the `ha` MCP server never
  connected and every chat ran blind — no entity states, no live context — even
  with an HA token configured. Corrected to Home Assistant's real Model Context
  Protocol Server endpoint, `/api/mcp` (Streamable HTTP), and added a regression
  test that asserts it. For chat to see your home you still need the **Model
  Context Protocol Server** integration enabled in Home Assistant (Settings →
  Devices & services → Add integration → *Model Context Protocol Server*) with
  entities exposed to Assist.

### Changed
- **Console: prefer the configured `HA_TOKEN`.** Clarified the built-in guidance
  so the console assistant always uses the token from the *HA Token* option and
  never relies on stale hand-saved token files.

## [1.7.1] — 2026-07-03

### Changed
- **Clarified the OAuth Token option.** When a subscription OAuth token (from
  `claude setup-token`) is set, the console header shows "Claude API" — this only
  reflects token-based login and still bills against your subscription, not the
  pay-per-use API. Added a note to the field description (EN/UK/PL) so it no
  longer looks like a billing switch.

## [1.7.0] — 2026-07-03

### Added
- **Usage endpoint for the `claude_ha` integration.** The prompt API now serves
  `GET /api/usage` (same bearer auth) with Claude token totals (today / recent /
  all-time, per model) and the prompt-API dollar cost — the same data as
  `ha-usage`, as JSON, cached a few minutes. Lets the companion integration
  expose a usage sensor in Home Assistant. `ha-usage --json` produces the same
  report on the command line.

## [1.6.0] — 2026-07-03

Reliability, localization, and usage visibility.

### Added
- **Self-healing.** The Supervisor now watches the console and restarts the
  add-on automatically if the web server ever stops responding, and the add-on
  reports a health status you can see in its info page (Docker `HEALTHCHECK`).
- **`ha-usage`.** A new command that summarizes your Claude token usage —
  today, the last N days, and all-time, broken down per model — plus the
  prompt-API dollar cost from the audit log. Handy for keeping an eye on plan
  or API spend.
- **Ukrainian and Polish translations** of the configuration screen — the
  add-on options now show in your Home Assistant language (українська, polski)
  alongside English.

## [1.5.0] — 2026-07-03

Opens the add-on to the companion **Claude** (`claude_ha`) Home Assistant
integration — so you can talk to Claude from Assist and automations, not just
the console.

### Added
- **Secure Prompt API** for the `claude_ha` integration — a new,
  bearer-authenticated endpoint on an internal-only port (8126, never published
  to the host). It is built for running Claude on **untrusted** chat/automation
  input, so it is far more locked down than the console: every prompt runs a
  fresh, stateless, read-only Claude with deny-by-default tools (shell, file and
  web tools removed), **no Supervisor or Home Assistant credentials in the child
  environment**, Home Assistant access only through the Model Context Protocol
  Server integration (limited to Assist-exposed entities), and a two-phase
  model where a state change is proposed and only performed after explicit
  confirmation. Requests are rate-limited, concurrency-capped, time-bounded,
  output-capped, secret-redacted, and audited (`ha-audit`).
- **Zero-config pairing.** The add-on generates the API token and advertises
  itself (host, port, token) to the integration through Supervisor discovery —
  nothing to copy by hand.
- New options: `prompt_api` (on by default), `api_token` (optional fixed token),
  `prompt_ha_token` (optional dedicated HA token for a least-privilege user).

The interactive console (ingress) is unchanged; the Prompt API is a separate
listener with its own authentication.

## [1.4.2] — 2026-07-03

### Fixed
- **Safety backups now actually work.** The add-on lacked the Supervisor
  permission to create backups, so the backup-before-risky-change net (1.4.0)
  and `ha-backup` failed with 403. The add-on now requests the `manager` role,
  which also lets Claude manage add-ons via the Supervisor API. (Caught by
  live-testing on a real Home Assistant.)

## [1.4.1] — 2026-07-03

### Security
- **Hardened the opt-in proactive monitor.** It now fetches the HA error log
  itself and hands it to Claude as untrusted *data* to analyse — with no tools,
  no Home Assistant credentials in Claude's environment, and no permission
  bypass — so a prompt injection hidden in log output cannot trigger any action.
  (The monitor is off by default.)

## [1.4.0] — 2026-07-03

Safety, awareness, and more Home Assistant know-how.

### Added
- **Backup before risky changes.** Before a Home Assistant Core restart/stop/
  update, a destructive shell op in the config tree, or an edit to a config
  file, the add-on makes a focused HA-Core backup automatically — debounced, and
  it prunes its own old auto-backups so they never pile up. `ha-backup` is also
  there to call directly.
- **Action audit log.** Every service call, config edit, restart and backup
  Claude makes is recorded; review it any time with `ha-audit`.
- **Notifications.** `ha-notify "…"` pings you in Home Assistant (the bell by
  default) when a long task finishes; set `HA_NOTIFY_SERVICE=notify.mobile_app_<device>`
  in Environment Variables to push to a phone, which also enables needs-input pushes.
- **Proactive monitoring (opt-in).** Set `monitoring_interval_hours` > 0 and
  Claude periodically reviews the error log and configuration, notifying you only
  when it finds something worth flagging. Off by default (it spends plan usage).
- **Four more HA skills** — `/ha-energy` (consumption & cost), `/ha-recorder-query`
  (sensor history trends), `/ha-lovelace-card` (design a card with a live
  screenshot preview), `/ha-blueprint` (import and use blueprints).

## [1.3.1] — 2026-07-03

### Added
- **ImageMagick and Pillow bundled.** The console now ships `magick`
  (ImageMagick) and Python `Pillow` out of the box, so Claude can crop, resize
  and convert images — e.g. trimming a dashboard screenshot before reading it —
  with no per-session setup. Fills a gap hit in real use where only a
  hand-installed Pillow was available.

## [1.3.0] — 2026-07-02

Makes the console feel like a real desktop terminal — snappy, crisp, and with
the full status line.

### Changed
- **Status line is now `ccstatusline`** — the same tool the desktop Claude Code
  uses — bundled in the image and seeded with the rich three-line layout (model,
  thinking effort, reset/weekly timers, git root/branch/changes, version, free
  memory, token counts, input/output speed, a context-usage bar, session clock,
  cost, and session/weekly usage). Replaces the earlier minimal script. Seeded
  only when no status line is configured, so a custom one is never overwritten.
- **New "Terracotta Noir" theme.** A crisp near-black canvas with a faint cool
  undertone makes Claude's coloured output and the terracotta cursor read as
  vivid jewel tones instead of muddy pastels; the foreground jumps to a razor
  15:1. Refined chrome: calmer monochrome toolbar icons, a terracotta-underlined
  active tab, interior padding, and a sleek inset scrollbar.

### Fixed
- **Responsiveness — typing and scrolling now feel native.** Disabled Nagle on
  the terminal socket (`setNoDelay`), which was holding each keystroke's echo up
  to ~40 ms — the main "mushy" feel. Wheel scrolling is instant again (dropped
  the 100 ms animation) at a desktop-native line count. tmux now passes 24-bit
  truecolour through (it was downsampling to 256, banding colours), and the
  palette renders exactly as designed (`minimumContrastRatio` no longer silently
  brightens dim text). Scrollback no longer rubber-bands the parent HA page.

## [1.2.1] — 2026-07-02

### Fixed
- **Terminal occasionally clipped to 80 columns (content filling only the left
  side of the panel).** The console's initial resize could reach the server
  before the pty had finished spawning and was dropped, leaving the pty — and
  so the tmux window — stuck at its 80x24 spawn size while the client rendered
  full-width. Early resize and input are now buffered and applied once the pty
  is ready, and the pty spawns at the client's real size. Complements 1.2.0's
  instant client-side fit so the terminal is full-width end to end, every open.

## [1.2.0] — 2026-07-02

A console-feel release: the terminal now opens instantly at full size and looks
the part on every device.

### Added
- **Rich status line in the embedded Claude.** A bundled `cc-statusline` script
  surfaces model, reasoning effort, working directory (with a 🏠 marker for the
  HA config root), git branch and dirty state, context-window remaining, lines
  changed, and Pro/Max plan usage — the same kind of at-a-glance context the
  desktop Claude Code shows. Seeded into `~/.claude/settings.json` only when no
  status line is configured, so a custom one is never overwritten.
- **Bundled JetBrains Mono (OFL).** A crisp, consistent terminal font on every
  client, served locally (no runtime download). Paired with a refined,
  brand-warm 16-colour theme, block cursor, styled selection and scrollbar, and
  `minimumContrastRatio` so dim colours stay legible.

### Fixed
- **The terminal now fills the panel instantly — no more starting small and
  growing.** The previous release chased the resize with a ladder of timers,
  which still flashed the 80x24 default before settling. The terminal is now
  held hidden until it has been fitted to a real-sized container and the webfont
  has loaded, then revealed already at full size; a `ResizeObserver` drives
  every later fit so panel, window and key-bar resizes track in the same frame.
  No timers, no flash, no growing.

## [1.1.4] — 2026-07-02

### Fixed
- **Terminal not filling the panel right after the add-on (re)starts.** On the
  first render — while the HA panel iframe is still animating to full size and
  the WebSocket is reconnecting — `fit()` could run against a not-yet-sized
  container and stick the terminal at its 80x24 default. Fitting is now guarded
  against zero-size, re-run on several settle timers and on `body` resize, so
  the terminal reliably grows to fill the panel once layout settles.

## [1.1.3] — 2026-07-02

### Fixed
- **Blank console (no tabs, empty terminal) behind real Home Assistant ingress.**
  HA ingress resolves the panel's relative asset URLs with a leading double
  slash (`…/<token>//vendor/xterm.js`). The static assets survived (Express
  normalizes it) but the xterm vendor scripts were served by exact-match routes
  that did not, so they 404'd; with `X-Content-Type-Options: nosniff` the HTML
  404 body was refused as a script, `Terminal` was undefined, and the frontend
  threw before rendering. The server now collapses leading slashes for both HTTP
  and WebSocket requests, so every asset resolves regardless of the ingress
  path shape. Only reproduced through the real ingress proxy, not direct access.

## [1.1.2] — 2026-07-02

### Fixed
- **Blank console after upgrading from 0.2.x.** The 0.2.x images were
  Alpine-based, so the Claude binary persisted in `/data` was a musl build.
  `/data` survives add-on updates, and the first-run copy was skipped when
  `/data/home/.local` already existed — so on the Debian-based 1.x images that
  musl binary was kept and could not execute (`cannot execute: required file
  not found`), leaving Claude dead and the terminal blank. The add-on now
  verifies the persistent binary actually runs and re-installs it from the image
  when it does not (login and sessions in `~/.claude` are preserved). Fresh
  installs were unaffected, which is why this slipped through.

## [1.1.1] — 2026-07-02

### Changed
- **Graceful fallback for autonomous mode.** `bypass_permissions` relies on the
  undocumented `IS_SANDBOX` escape hatch to run `--dangerously-skip-permissions`
  as root. If a future Claude Code version stops honoring it, the add-on now
  detects that at startup (a credential-free pre-flight) and launches Claude
  *without* the flag plus a clear notice — instead of the Claude tab erroring.
  When the flag is accepted (the normal case) nothing changes.

## [1.1.0] — 2026-07-02

Turns the add-on into a zero-prep AI workstation for Home Assistant: the tools
Claude needs are preinstalled and pre-wired, so a fresh session is productive
immediately.

### Added
- **Browser testing built in.** Chromium (+ CJK/emoji fonts) is preinstalled;
  `ha-shot <dashboard-path> [out.png] [WxH]` captures an authenticated Lovelace
  dashboard to PNG, and a Playwright MCP server (`browser_navigate`,
  `browser_take_screenshot`, …) is registered for interactive browser work —
  both driving the system Chromium, no per-session install.
- **HA Token option (`ha_token`).** A Long-Lived Access Token, stored by the
  Supervisor so it persists across updates. When set it enables dashboard
  screenshots, `hass-cli`, the `hass-mcp` MCP server, and WebSocket/REST access
  as the user. Optional — everything else works without it.
- **Bundled Home Assistant skill pack**: `/ha-config-edit`, `/ha-automation`,
  `/ha-debug`, `/ha-entity`, `/ha-screenshot`, `/ha-backup`, `/ha-addon`,
  `/ha-onboard` — installed into the persistent config on first start.
- **Bundled general plugins** (Anthropic marketplaces): superpowers,
  frontend-design, skill-creator, security-guidance, context7, code-review,
  code-simplifier, feature-dev, commit-commands, claude-md-management, hookify,
  document-skills. Installed once and kept across updates.
- **Declarative extras**: `plugins`, `marketplaces`, and `skills_git` options
  to add your own plugins/marketplaces/skills on top of the bundled pack,
  reconciled on every start.
- **Preinstalled CLIs**: `ha` (Supervisor CLI), `yq` (YAML), `hass-cli`, plus
  `ha-check` and `ha-state` helpers, all documented in the built-in `CLAUDE.md`.

### Notes
- Provisioning runs in the background and is idempotent — it never blocks the
  console and only installs what is missing.
- The image is larger than 1.0.0 (bundled Chromium and tools).

## [1.0.0] — 2026-07-02

Complete rework: the ttyd terminal is replaced by a purpose-built web console
(Node.js + xterm.js 6) designed for HA ingress, plain-HTTP setups, and mobile
companion apps.

### Added
- **Tabs**: the Claude session plus any number of shell tabs. Exiting Claude
  opens a restart menu (restart / shell / update / resume) instead of killing
  the session.
- **Clipboard that works everywhere**: selection copies automatically
  (Shift+drag); the ⧉ menu copies the visible screen, recent output, or full
  history straight from tmux without selecting; OSC 52 copies from Claude
  itself are captured. When the browser blocks clipboard access (plain HTTP,
  Android WebView), copies land in a 📥 tray for one-tap manual copy.
- **File and image attachments**: drag & drop, clipboard image paste, and a
  file picker (camera/gallery on phones). Files are streamed to
  `/data/uploads` and the path is typed into Claude's prompt. Retention is
  configurable (`upload_retention_days`).
- **In-place CLI updates**: ⬆ toolbar button or `update-claude [version]` in
  any shell tab; only the Claude session restarts, never the add-on.
- **Mobile key bar** (Esc, Tab, ⇧Tab, ^C, arrows, /, @) and a full-screen
  kiosk toggle that hides the HA chrome.
- **Remote Control option** (`remote_control`): runs `claude remote-control`
  in an extra tab so the official Claude mobile app can drive the session.
- Automatic reconnect with session keep-alive; expired ingress sessions
  reload transparently.

### Changed
- Base image: Alpine → Debian 13 (eliminates musl-related breakage of the
  native Claude installer; better MCP/npm compatibility).
- `ingress_port` is now a fixed 8099; uploads stream through ingress
  (`ingress_stream` already enabled).
- tmux now runs with `allow-passthrough on` and `set-clipboard on` so
  Claude's own copy path reaches the browser.

### Removed
- ttyd (and its bundled xterm.js 5.x) — replaced by the built-in console.

## [0.2.5] — 2026-04-14

### Changed
- **Mouse wheel now scrolls terminal history.** `/etc/tmux.conf`
  ships with `set -g mouse on` and `history-limit 50000`, so wheel
  events scroll through 50k lines of tmux scrollback instead of
  being silently swallowed by Claude's mouse tracking.
- **Selection now uses `Shift+drag`.** With `mouse on`, plain drag
  and right-click are consumed by tmux / Claude, but xterm.js's
  `SelectionService.shouldForceSelection()` short-circuits CSI
  forwarding whenever Shift is held on non-Mac
  (`Terminal.ts:780`). So `Shift+drag` still produces a native
  browser selection that `Ctrl+Shift+C` copies, and
  `Shift+right-click` still opens the browser context menu.
- **xterm.js scrollback bumped from 1000 to 10000 lines**
  (`-t scrollback=10000`). tmux owns the long history, but
  xterm.js's own scrollback is what `Shift+PageUp` and the wheel
  draw on directly; the previous 1000-line default filled too
  quickly.
- Welcome banner reorganised into a single **Mouse / clipboard**
  section listing wheel / copy / paste / Shift-bypass /
  right-click / clickable URLs / OPEN WEB UI escape hatch.

This re-enables `set -g mouse on`, which was removed in v0.2.2
because plain drag landed in tmux's copy-mode buffer with no
fallback. v0.2.5 keeps `mouse on` and relies on xterm.js's
existing Shift-modifier bypass for browser-side selection — that
path was always present, just unused.

## [0.2.4] — 2026-04-14

### Fixed
- **Copy from the terminal works reliably across browsers.** ttyd is
  launched with `-t rendererType=dom` (xterm.js DOM renderer) instead
  of ttyd 1.7.7's hardcoded WebGL default. With WebGL, xterm.js
  paints terminal text to a canvas and `window.getSelection()`
  returns only an accessibility-layer proxy of the visible text;
  ttyd's copy-on-select path (`document.execCommand('copy')` on
  `terminal.onSelectionChange`) then silently no-ops in browsers
  that exclude that proxy from real selections — notably the HA
  Android app WebView. The DOM renderer emits real text spans, so
  native browser selection, `Ctrl+Shift+C`, and right-click Copy
  all behave normally.
- **Paste at Claude's prompts works.** Added
  `-t ignoreBracketedPasteMode=true` so xterm.js sends pasted text
  as raw bytes instead of wrapping it in DECSET 2004 escapes
  (`\e[200~…\e[201~`). With the wrapping, paste at Claude's
  interactive prompts produced no output at all; the flag restores
  `Cmd+V` / `Ctrl+Shift+V` for the OAuth code and regular input.
  Side effect: `bash`/`zsh` no longer distinguish pasted text from
  typing (multi-line shell paste executes line-by-line) and `vim`
  loses paste autodetect — use `:set paste` manually if needed.

### Changed
- Welcome banner documents two xterm.js behaviors users will hit
  inside Claude:
  - **Mouse tracking.** Claude enables DECSET 1000/1002/1003, so a
    plain drag or right-click inside Claude is forwarded to Claude
    rather than starting a browser selection or opening the browser
    context menu. Hold `Shift` to override: `Shift+drag` selects
    text, `Shift+right-click` opens the browser context menu
    (Copy / Paste).
  - **Focus for `Ctrl+Shift+V`.** xterm.js's hidden textarea needs
    keyboard focus to receive the paste event — click in the
    terminal first after switching tabs to copy an OAuth code.

## [0.2.3] — 2026-04-14

### Fixed
- In-terminal authentication via `claude` (the classic login flow) is usable
  again in the HA sidebar. The `-t copyOnSelect=true` / `cursorBlink=true` /
  `rightClickSelectsWord=false` / `macOptionIsMeta=true` options added in
  v0.2.1 were either silently ignored (there is no `copyOnSelect` in ttyd or
  xterm.js) or interfered with how the HA ingress iframe proxies mouse
  events and clipboard permissions. Combined with the bundled
  `/etc/tmux.conf` (added at the same time), the result was that selecting
  text did not copy and pasting the OAuth code failed. Both are now gone —
  the ttyd invocation is back to the minimal v0.1.x form and tmux runs on
  its own defaults.

### Changed
- Welcome banner in the tmux session now documents the actual working
  shortcuts (`Ctrl+Shift+C` / `Ctrl+Shift+V`, right-click, clickable URLs)
  and points at "OPEN WEB UI" as the escape hatch when the sidebar iframe
  misbehaves in a given browser.
- When no credentials are configured and no prior login exists on disk, the
  banner prints a short two-option first-time-setup guide before dropping
  the user at the shell — so the login step is not a guessing game.

## [0.2.2] — 2026-04-14

### Fixed
- Mouse selection now actually copies to the browser clipboard. v0.2.1
  shipped `set -g mouse on` in the bundled tmux config, which made tmux
  intercept every mouse event before xterm.js could see it. The result
  was that drag-to-select went into tmux's internal copy-mode buffer and
  never reached the browser clipboard — the OSC 52 forwarding attempt
  also had double-escaped backslashes in `terminal-overrides`, so even
  that path was broken. The fix is simpler: leave tmux's mouse off and
  let xterm.js handle selection natively. With ttyd's `copyOnSelect=true`
  (shipped in v0.2.1), drag-to-select now copies straight to the
  browser clipboard, and right-click falls through to the browser's
  context menu (so paste works there too).

## [0.2.1] — 2026-04-14

### Added
- `oauth_token` config option — paste a long-lived OAuth token generated by
  `claude setup-token` (on any machine with a normal browser) to skip
  interactive login inside the HA ingress terminal entirely. Exported as
  `CLAUDE_CODE_OAUTH_TOKEN` at startup. Valid ~1 year, subscription-based.
- `/etc/tmux.conf` with mouse support, clipboard forwarding (OSC 52),
  50k-line scrollback, and zero escape-time. Users can still override in
  `~/.tmux.conf`.
- ttyd flags for better terminal UX:
  - `copyOnSelect=true` — selecting text with the mouse auto-copies it,
    which fixes OAuth URLs copying as mangled multi-line strings.
  - `cursorBlink=true`, `macOptionIsMeta=true`, `rightClickSelectsWord=false`
    (so the browser's right-click context menu / paste still works).

### Changed
- DOCS.md now recommends the `oauth_token` path for subscription users and
  documents the HA-ingress-iframe clipboard quirk plus the "open in new tab"
  workaround.

## [0.2.0] — 2026-04-14

### Fixed
- `--dangerously-skip-permissions` now works inside the add-on. Recent Claude
  Code versions refuse the flag when the process runs as root; the container
  now exports `IS_SANDBOX=1` so Claude recognizes the container as a sandbox
  and allows the flag.
- Claude version no longer "rolls back" after HA or add-on updates. On every
  startup the add-on compares the Claude binary bundled in the image with the
  one in persistent storage (`/data/home/.local/bin/claude`) and syncs the
  newer one. Previously, the persistent binary was only seeded on first run,
  so a newer bundled binary from an image rebuild was never picked up.
- Authentication (`claude auth login`) now persists across container restarts.
  The Dockerfile previously set `ENV HOME=/root`, which s6-overlay copied into
  the container environment. The `with-contenv` shebang on `start-claude`
  re-loaded that HOME, overriding the `HOME=/data/home` export from the parent
  `run` script. As a result, Claude was writing OAuth tokens and session state
  to `/root/.claude/` (ephemeral) instead of `/data/home/.claude/` (persistent).
  HOME is now set inline during build only (not as `ENV`), and `start-claude`
  explicitly re-exports `HOME=/data/home` as a defensive measure. This also
  fixes `claude --resume` and session history persistence.

### Added
- `extra_args` option: extra CLI arguments appended to the default `claude`
  invocation (one per entry).
- `launch_command` option: full command string that replaces the default
  `claude` invocation when set (escape hatch for advanced customization).

## [0.1.1] — 2026-03-30

- Version bump to force HA image rebuild.

## [0.1.0] — 2026-03-30

### Added
- Initial release of Claude Code add-on for Home Assistant
- Web terminal via ttyd with xterm.js/WebGL renderer, accessible from HA sidebar
- tmux session persistence — browser disconnect does not kill the Claude session
- Claude Code native binary (supports amd64 and aarch64)
- Auto-update: Claude Code updates independently of the add-on version
- Full Home Assistant integration:
  - Mounts `/homeassistant`, `/share`, `/media`, `/ssl`, `/backup`
  - Supervisor API and HA Core API access via `$SUPERVISOR_TOKEN`
  - Default `CLAUDE.md` with HA-specific context, API examples, and config patterns
- `bypass_permissions` option: `--dangerously-skip-permissions` mode
- `model` option: override Claude model
- `custom_instructions` option: append custom text to CLAUDE.md
- `environment_vars` option: inject additional environment variables
- `init_commands` option: run shell commands at startup
- Full MCP server support (configure via `.mcp.json` or `claude mcp add`)
- Full skills and plugin support
- Binary and config persist in `/data/home/` across add-on restarts
