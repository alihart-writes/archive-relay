# Archive Relay — GitHub Pages + Roku

## Publish the website
1. Sign into GitHub as alihart-writes.
2. Create a public repository named archive-relay (or open your existing repo of that name).
3. Extract this website ZIP. Upload its contents, including the config and downloads folders, directly into the repository root. Do not upload the ZIP itself as the website.
4. Commit to main.
5. In Settings > Pages, select Deploy from a branch, main, / (root), and Save.
6. Once the deployment completes, visit https://alihart-writes.github.io/archive-relay/ .
7. The website includes the native Roku installer ZIP under downloads/ and a setup guide.

## Updating channels
Edit config/settings.json in GitHub. The browser and Roku use the same categories. Roku refreshes remote configuration on launch or Star; it falls back to its bundled configuration if unavailable. If using another account/repo, edit the Roku ZIP's config/settings.json remoteConfigUrl and rebuild the installer.

## Operating modes
- Discovery: search each Internet Archive collection, license-filter returned metadata and request a listed MP4.
- Schedule: edit scheduleUrl to point to an authorized compatible feed, if you have one. No real feed is included. See setup.html and the Roku README for the contract.

The web player plays provider-hosted media, with no accounts or analytics. Remote API requests may be refused by the provider or fail because of CORS; no server-side proxy is bundled. Roku installation and actual playback have not been tested. The interface is independent of Spelunkr and no original Spelunkr assets or code are included.
