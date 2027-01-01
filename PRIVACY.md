# Privacy

Last updated: January 1, 2027

## Add-on data

Lofi Town for Anki does not query or change your Anki collection. It does
not send card content, review counts or study activity to any service.

The add-on stores these items locally:

- Panel visibility, position, size, zoom, and appearance settings.
- One answer count per local calendar date in the active Anki profile when
  study activity is on. Each review answer increments the count. The add-on
  stores no card IDs, answers, ratings or deck names. It does not import
  earlier history or sync counts between devices.
- An isolated browser profile, including Lofi Town cookies, local storage, and
  cache files, inside the add-on's `user_files/` directory.

The current session count, selected review goal, local focus and break timers,
and aggregate session recap are kept in memory. The recap contains only answer
events, focused duration, and completed target counts. It is discarded after it
is rendered or when the Anki profile closes. This information is not written to
the collection or sent to Lofi Town.

## GitHub updates

The GitHub build checks for a stable release on Decks once a day and saves
the last successful check time locally. GitHub receives a request for public
release information, including your IP address and a generic add-on identifier.
The check sends no profile, account or study data. Turn off **Check GitHub for
updates daily** under **Tools > Lofi Town Settings...** to use manual checks only.
The add-on downloads and verifies the package only if you choose **Install update**.
AnkiWeb installations use Anki's own update system.

## Lofi Town service

The panel loads `https://app.lofi.town`. Network requests, account information,
and service activity are handled by Lofi Town under the
[Lofi Town privacy policy](https://www.lofi.town/privacy-policy).

The add-on does not send Anki collection data to the Lofi Town service. Its
isolated browser profile is separate from the user's normal web browser.

## Sign-in

Google and Discord sign-in open in the system browser. The response returns to
a random, single-use address on `127.0.0.1` that expires after five minutes.
The add-on does not log or persist the authorization code.

## Removing data

Daily counts belong to your local Anki profile and can outlast the add-on.
Before uninstalling, select **Clear this profile's activity on save** in
**Tools > Lofi Town Settings...** and choose **Save**. Repeat for each
profile you want to clear. Turn off **Study heatmap and daily streak** to
stop counting new answers.

Delete the add-on through **Tools > Add-ons** to remove it from Anki. If a
manually managed copy remains, close Anki and remove its `user_files/web-profile`
and `user_files/web-cache` directories to clear the local Lofi Town session and
cache.

Removing local add-on data does not delete a Lofi Town account. See the
[Lofi Town privacy policy](https://www.lofi.town/privacy-policy) for account and
data requests.

Privacy questions can be sent to `contact@lofi.town`. Report security issues
privately according to [SECURITY.md](SECURITY.md).
