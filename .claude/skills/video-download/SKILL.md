---
name: video-download
description: Download a video, its audio, thumbnail, subtitles or metadata from a social link (Instagram, TikTok, YouTube, X, Facebook, Reddit, Twitch, Vimeo, 1,000+ sites) with yt-dlp, free and with no credits. Use it for any "download / grab / get the video / subtitles / transcript of this link" request, before reaching for a paid tool such as VidIQ.
---

# Video download (yt-dlp)

`yt-dlp` is installed by the environment setup script. No account, no credits.

| Need | Command |
|------|---------|
| Video (mp4) | `yt-dlp -f "bv*+ba/b" --merge-output-format mp4 -o "%(id)s.%(ext)s" URL` |
| Audio only | `yt-dlp -x --audio-format mp3 -o "%(id)s.%(ext)s" URL` |
| Title, views, likes, duration (no download) | `yt-dlp -s --dump-json URL` |
| Subtitles | `yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "he,en" URL` |
| Thumbnail | `yt-dlp --skip-download --write-thumbnail URL` |

- A transcript of a video with no subtitles: download audio, then use the `audio-local` skill (`transcribe`, Hebrew supported).
- Instagram, TikTok, X and Facebook sometimes need a logged-in session: add `--cookies-from-browser chrome` on the user's own machine.
- A carousel of photos has no video; yt-dlp answers "No video formats found". That is not a bug.
- In the cloud container the network allowlist blocks most social hosts and the rotating Instagram CDN, so downloads fail there with a proxy 403. Run it on the user's machine, or ask them to allow the host.
- Only download what the user owns or may use.
