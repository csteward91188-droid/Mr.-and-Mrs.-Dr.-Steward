# The Steward Wedding

**Dr. Christopher Steward & Elizabeth Barry**

Sunday, April 11, 2027 · The Brim · Kansas City, Missouri

[View the wedding invitation](https://csteward91188-droid.github.io/Mr.-and-Mrs.-Dr.-Steward/)

<!--
TITLE: Steward Wedding Website Documentation
AUTHOR: Christopher Steward P.h D.
VERSION: 1.7.0
UPDATED: 2026-12-31 15:18 CST
DESCRIPTION: Setup, maintenance and troubleshooting for the wedding invitation.
-->

## Website overview

A mobile-friendly wedding invitation hosted on GitHub Pages. The website contains an animated envelope, a spring botanical theme, wedding information, a countdown, an interactive photo carousel and an embedded Survey123 RSVP form.

| Feature | Status |
|---|---|
| Animated invitation envelope | Included |
| Engagement portrait and photo carousel | Included |
| Automatic photo conversion and deployment | Included |
| Survey123 RSVP form | Configured |
| Words of Love guestbook | Ready for a public approved-message table |
| Interactive venue map | OpenStreetMap included, optional public AGOL map |
| Wedding day weather | NWS climate normals now, automatic NWS date-specific forecast within its forecast horizon |

## Repository structure

```text
Mr.-and-Mrs.-Dr.-Steward/
├── .github/
│   └── workflows/
│       └── deploy.yml
├── images/
│   ├── hero/
│   │   └── IMG_8836.webp
│   └── gallery/
│       ├── IMG_8832.webp
│       ├── IMG_8834.webp
│       └── ... additional photos
├── build_gallery.py
├── index.html
└── README.md
```

GitHub Actions generates the published website in a temporary `_site/` directory. Do not upload or edit that directory in GitHub.

| File | Version | Purpose |
|---|---|---|
| `index.html` | 1.7.0 | Invitation, carousel, RSVP, guestbook, venue map and weather |
| `build_gallery.py` | 1.5.0 | Converts and validates gallery photos, generates image cards and stages the website |
| `.github/workflows/deploy.yml` | 1.5.0 | Automates photo conversion, saves converted files and deploys GitHub Pages |

## Add new photos

No command or HTML change is needed.

1. Open the [gallery folder](https://github.com/csteward91188-droid/Mr.-and-Mrs.-Dr.-Steward/tree/main/images/gallery).
2. Select **Add file > Upload files**.
3. Upload JPG, JPEG, PNG or WebP photos directly into `images/gallery/`.
4. Commit the changes to the `main` branch.
5. Open the [Actions tab](https://github.com/csteward91188-droid/Mr.-and-Mrs.-Dr.-Steward/actions) and wait for **Build and deploy wedding website** to finish.
6. Refresh the wedding website.

The workflow converts new JPG, JPEG and PNG files to WebP, corrects photo orientation, resizes oversized photos, verifies the converted files and saves them in the gallery folder. The original JPG, JPEG or PNG files are removed from the current branch after successful conversion and validation. Existing WebP files are preserved without re-encoding.

| Conversion setting | Value |
|---|---|
| Maximum dimension | 1,600 pixels on the longest side |
| WebP quality | 85 |
| Aspect ratio | Preserved |
| Orientation | Corrected from EXIF |
| Metadata | EXIF and XMP omitted from converted photos |
| Transparency | Preserved for PNG images with transparency |
| Duplicate output filenames | Unique names assigned |

Keep full-resolution originals on your own computer. Removing a file from the current branch does not remove it from Git history. Do not upload private photographs or photos containing sensitive metadata to the public repository. HEIC, GIF, animated PNG and other unsupported formats should be converted to a supported still-image format before upload.

The carousel displays three thumbnails on desktop, two on tablet and one on a phone. Guests can swipe, select the arrow controls or open a photo in the full-screen viewer. Thumbnails are cropped to a consistent size, but the viewer preserves the full photo aspect ratio. The original six engagement photos appear first, followed by other images in alphabetical filename order.

To remove a photo from the gallery, delete its WebP file from `images/gallery/` and commit the change. Keep the portrait in `images/hero/` separate from the gallery.

## First-time deployment or workflow repair

These settings are only needed when setting up the website or repairing a deployment.

1. Confirm that the repository contains `index.html`, `build_gallery.py` and the two image folders.
2. Confirm that the workflow file is at **`.github/workflows/deploy.yml`**. A YAML file in the root directory will not start the custom workflow.
3. Navigate to **Settings > Pages > Build and deployment**.
4. Set **Source** to **GitHub Actions**, rather than **Deploy from a branch**.
5. The supplied workflow requests permission to write repository contents, publish Pages and obtain a deployment identity token. If a repository policy prevents the automated commit, review **Settings > Actions > General > Workflow permissions** and the main branch protection rules. Enable the permissions needed for the intended repository workflow. Do not disable unrelated security protections.
6. Under **Actions**, select **Build and deploy wedding website**. If needed, choose **Run workflow** on the main branch.

The workflow runs on pushes to `main` and supports manual runs. It builds and validates the photo gallery, commits the optimized photo files if necessary, then uploads and deploys the generated site.

## Edit wedding information

Open `index.html` and locate the `WEDDING_CONFIG` object near the script section.

| Setting | Purpose |
|---|---|
| `partnerOne`, `partnerTwo` | Names |
| `date` | Wedding date in YYYY-MM-DD format |
| `ceremonyTime` | Display text for the ceremony time |
| `survey123EmbedUrl` | Public Survey123 embed link |
| `agolMapEmbedUrl` | Optional public ArcGIS web map embed link |
| `venueLatitude`, `venueLongitude` | Venue coordinates for the map and NWS point forecast |
| `venueTimeZone` | Time zone for selecting the exact forecast date |
| `guestbookTableUrl` | Public approved-message table REST URL |
| `guestbookMessageField` | Text field containing approved well-wishes |
| `guestbookNameField` | Text field containing approved display names |
| `guestbookObjectIdField` | Table object ID field |
| `showEnvelope` | Enable or disable the envelope animation |

Commit changes after editing the source HTML. Keep the `GALLERY_START` and `GALLERY_END` comment markers intact. The gallery builder replaces the contents between those markers during deployment.

Do not place private data, credentials, API keys or access tokens in this public repository.

## RSVP and guestbook

Guests can submit their RSVP directly from the website through the embedded public Survey123 form. A fallback link is available when the iframe cannot display.

The Words of Love guestbook reads approved messages from a separate public, read-only ArcGIS Online hosted table. Keep the original RSVP response table private. The public form must allow guest submissions without allowing guests to read other responses.

Suggested guestbook table fields:

| Field | Type | Purpose |
|---|---|---|
| `OBJECTID` | Object ID | Automatically assigned |
| `display_name` | Text | Guest name approved for display |
| `message` | Text | Approved advice or well-wish |

Only copy messages and names into the public table after verifying the guest's publication permission and approving the content. Never connect the guestbook to the full RSVP dataset.

Once the table is created, copy its public HTTPS ArcGIS REST URL ending in `/FeatureServer/0` (or the actual table number) into `guestbookTableUrl`. If the field names differ, update the corresponding configuration values.

The guestbook refreshes every two minutes while the page is visible. It displays an empty-state message until approved records become available. Automated synchronization from the private Survey123 table is a future task.

## Venue map and weather

The venue is [The Brim](https://www.thebrimkc.com/) at 14150 NW Walker Rd, Kansas City, MO 64163. The site includes an interactive OpenStreetMap embed centered near the reception building (39.35065, -94.66026), directions links for Google and Apple Maps, and a venue website link.

To replace the map with your own ArcGIS Online web map, share it publicly and copy its HTTPS embed URL into `agolMapEmbedUrl`. Leave that setting blank to retain OpenStreetMap. A map that requires an ArcGIS login will not work for all guests.

The weather section displays NWS Kansas City International Airport daily climate normals for April 11 until the actual wedding date enters the NWS forecast window:

| Historical average | Value |
|---|---|
| Normal high | 64°F |
| Normal low | 42°F |
| Normal daily precipitation amount | 0.12 in |

Source: [NWS Kansas City daily climate normals](https://www.weather.gov/eax/eaxclinormals), KMCI, April 11. These are historical averages, not a prediction or precipitation probability.

Within seven days of the wedding (starting April 4, 2027), the website checks the [NWS public forecast API](https://www.weather.gov/documentation/services-web-api). When the wedding day appears in the forecast, the section automatically displays the daytime high, precipitation chance, winds, forecast description and overnight low after the wedding when available. It checks for updates every 30 minutes while the page is visible.

Missing forecast fields remain unavailable. If the forecast is not yet issued or the service fails, the section returns to climate normals and links to the full NWS forecast. No API key, scheduled notebook or manual GitHub deployment is required for weather updates. After the wedding date passes the site returns to historical climate averages, not historical observations.

## Optional local preview

With Python 3 installed, run the following commands from the repository root:

```bash
python -m pip install Pillow==13.0.0
python build_gallery.py
```

Open `_site/index.html` in a browser. This local preview command does not remove the original images. The GitHub deployment uses the optional `--replace-originals` flag to save converted photos and remove original uploads after validation.

## Troubleshooting

| Problem | Check |
|---|---|
| No new photos appear | Verify they are directly inside `images/gallery/`, not the repository root or a nested directory |
| Only `pages-build-deployment` runs | Check workflow location and select GitHub Actions in Pages settings |
| Conversion fails | Inspect the conversion step for corrupt or unsupported files. Correct the file and commit again |
| Saving converted photos fails | Check repository write permissions or branch protection. If main changed during the run, rerun on the latest main branch |
| Deployment succeeded but gallery still looks old | Refresh the page, or open a private browser tab to avoid cached files |
| Guestbook is empty | Confirm that the public approved-message table URL and field names are correct and that it contains approved records |
| RSVP requires sign-in | Check public Survey123 submission settings without exposing private responses |

## Version history

- **1.7.0:** Added an interactive venue map, directions, historical daily climate normals and automatic wedding-day NWS forecasts.
- **1.6.0:** Replaced the long gallery grid with a responsive swipeable carousel, navigation arrows and photo position indicator.
- **1.5.0:** Added automatic JPG, JPEG and PNG conversion, WebP optimization, image validation and verified original replacement.
- **1.4.0:** Added the Words of Love guestbook with a public approved-message table integration.
- **1.3.0:** Added automatic WebP gallery generation and full-screen photo viewing.
- **1.2.0:** Added the engagement portrait and photo gallery.

**Author:** Christopher Steward P.h D.
