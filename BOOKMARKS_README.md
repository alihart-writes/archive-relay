# Archive Relay — Local bookmarks update

## Deploy
Upload the contents of this ZIP to the root of the existing `archive-relay` GitHub Pages repository. The only existing file changed is `index.html`. If the live repository has newer media or code than the saved December 20 package, merge the HTML changes instead of overwriting newer work. All original RSS feeds, OPML, catalog configuration and feed generator are unchanged.

## Use
- Watch video: existing playback routing; unavailable/direct-link-unconfirmed entries use their original provider.
- Save locally: stores the media record on the current browser using the existing bookmark storage key; does not download the media or send the bookmark anywhere.
- Share to Discord: opens a dialog containing the title, channel, year/publisher/description when known, source and media URLs when available, and rights/status notes. Copy the text and paste into a Discord conversation or channel. It does not post automatically.
- Original source: opens the originating item.
- My Bookmarks: search, channel filter, remove, export JSON or CSV, and import either bookmark format. Duplicate entries are skipped. Export before clearing browser data.

The Discord link currently opens the Discord web app. To direct it to a specific community, replace the `href` of the `discord-link` element with your server's public invite URL. Do not put bot tokens or webhook credentials in this public GitHub repository.

No backend, account registration, user-id collection or bookmark telemetry has been added. Existing media providers still receive ordinary requests when their content is loaded or played. Local browser storage is not a cross-device sync service. The metadata exports contain only saved media records, not video files.

## Validation
JavaScript syntax checked. Local bookmark logic, duplicate handling, CSV quoting, source URL sanitization, share payload, and removal tested with a simulated DOM and local storage. The original 12 RSS files parse as XML; all non-HTML original files are byte-identical. Live playback, real Discord and full browser rendering were not verified because the local browser runtime was unavailable.
