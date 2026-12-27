# Archive Relay — Local bookmarks update

## Deploy
Upload the contents of this ZIP to the root of the existing `archive-relay` GitHub Pages repository. The only existing file changed is `index.html`. If the live repository has newer media or code than the saved December 20 package, merge the HTML changes instead of overwriting newer work. All original RSS feeds, OPML, catalog configuration and feed generator are unchanged.

## Use
- Watch video: existing playback routing; unavailable/direct-link-unconfirmed entries use their original provider.
- Save locally: stores the media record on the current browser using the existing bookmark storage key; does not download the media or send the bookmark anywhere.
- Original source: opens the originating item.
- My Bookmarks: search, channel filter, remove, export JSON or CSV, and import either bookmark format. Duplicate entries are skipped. Export before clearing browser data.

No backend, account registration, user-id collection or bookmark telemetry has been added. Existing media providers still receive ordinary requests when their content is loaded or played. Local browser storage is not a cross-device sync service. The metadata exports contain only saved media records, not video files.

## Validation
JavaScript syntax checked. Local bookmark logic, duplicate handling, CSV quoting, source URL sanitization and removal tested with a simulated DOM and local storage. The original 12 RSS files parse as XML; all non-HTML original files are byte-identical. Live playback and full browser rendering were not verified because the local browser runtime was unavailable.

## Cast / Mirror screen

Use the new button beside the video player. Choose the operating system or browser for step-by-step screen mirroring instructions: AirPlay on iPhone/iPad and Mac, Android screen casting, Chrome screen/tab casting, Windows wireless display, or a wired display. When a direct HTML video is loaded and the browser exposes an AirPlay or Remote Playback picker, the dialog also provides a separate button to choose a playback device. Whole-screen mirroring remains under device/browser control. Embedded media players may offer their own controls; availability depends on browser, source and receiving hardware. No capture, uploads, telemetry, or third-party casting SDK has been added.

Verified JavaScript syntax and tested the device picker and fallback branches using simulated APIs. Actual TV connections and playback are not hardware-tested. Native video casting is not equivalent to full screen mirroring.

## Bisan Archive (wizard_bisan1) (channel 104)

This source-backed channel uses the supplied public Are.na collection and its exact RSS feed:
- Collection: https://www.are.na/autonomousarchive-ytveqyyhfmm/bisan-ouda-wizard_bisan1-archive-press
- RSS: https://www.are.na/autonomousarchive-ytveqyyhfmm/bisan-ouda-wizard_bisan1-archive-press/feed/rss
- Archive Relay deep link: https://alihart-writes.github.io/archive-relay/?channel=bisan-ouda-wizard-bisan1

When selected, the player attempts to list the collection's public media blocks, then falls back to the RSS feed if the collection API fails. It identifies supported playable links and leaves other links as source-only entries. The feed is included directly in the OPML; it is not replaced by an empty locally generated RSS file. The feed may cover only recent entries. No count has been fabricated, and existing curated channel totals are unchanged. The collection and RSS endpoints returned HTTP 403 in the development environment, so individual entries and playback have not been independently verified.

If access is blocked by a visitor's browser, the page exposes the original collection and a refresh control. Optionally run `python3 sync_bisan_feed.py` in a network environment where the public RSS feed is accessible, or `python3 sync_bisan_feed.py --rss-file saved-feed.xml` with a locally saved feed. Commit the generated `bisan-ouda-snapshot.json` alongside index.html. The page uses this snapshot if live loading fails. The script stores only media metadata and URLs, not media files, and does not replace an existing snapshot on a failed or empty retrieval.

The channel supports existing local bookmarks and device-controlled screen mirroring.

## Continuous channel playback, guide and floating player

Use **Start channel loop** to automatically play compatible direct video listings in the selected channel, repeat the queue at its end, and skip failed or unsupported files. Previous/Next and Shuffle are available while looping. **Restart Video** seeks the current native video to the beginning (or reloads a supported embedded player at its starting position) without changing the channel. The browser may require a user click to start sound. Source-only and third-party embedded media that cannot provide reliable native completion events are skipped in continuous mode; they remain manually accessible. This especially affects source-backed collections when direct video files are absent. Stop channel loop stops automatic advancement, not the current playback.

The numbered Channel Guide shows the configured channels, listed counts, program lineups and RSS subscriptions. Tune in selects the channel and starts its compatible loop where available. These are playlists, not a wall-clock synchronized television broadcast. Unknown durations are not invented. Channel 104 continues to display unverified source totals until its Are.na records can be loaded.

While scrolling below the full player, an active video becomes a corner mini-player using the same media element, not a second stream. Expand returns to the full player; dismiss hides the mini-player until the viewer returns to the player. The current video may continue playing when dismissed. No remote streaming server or account has been introduced.

The Channel Guide uses fixed three-digit user-assigned channel numbers, grouped by their ranges. Original internal channel keys, original source URLs, RSS filenames, bookmark keys and RSS item identifiers remain stable.

## Fixed channel lineup

- 001 - Educational Films
- 003 - Government Films
- 005 - Documentaries
- 008 - Newsreels
- 009 - Historical Footage
- 101 - Palestine Archival Footage
- 104 - Bisan Archive (wizard_bisan1)
- 201 - Shhh!!! | Silent Cinema
- 203 - Classic Animation
- 301 - 90s Cartoons
- 306 - Mad Man In A Box | Doctor Who
- 307 - Star Trek
- 420 - Kurt Cobain | NIRVANA
