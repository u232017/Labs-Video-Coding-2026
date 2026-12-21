# Practice 2 · Exercise 5 · HLS playback

## My prompt

> Package the encoding ladder as HLS or DASH. Play it in a web player and make a video showing quality changes between renditions.

## Agent response

[Watch the recording](Quality-switching.mp4). Chrome plays Big Buck Bunny from a single HLS master playlist. The highlighted control follows the dimensions reported by the video element. The lower labels show the target video bitrates from Exercise 4.

### How did we package the ladder?

[package.ps1](package.ps1) uses FFmpeg stream copy to package the four H.264 and AAC files into HLS video on demand. The local [master playlist](../video_outputs/hls5/stream20/master.m3u8) links to a media playlist for each resolution. Generated segments stay outside Git.

### How did we verify the switches?

Playwright clicked the quality buttons in the [hls.js player](player.html). The recording shows 360p → 480p → 720p → 1080p → 360p. Chrome fetched segments from all four variants. The test waited for the actual video height after each selection.

These are manual quality changes driven by the player controls. We did not simulate changes in network speed. The source for this run was the 20-second Full HD clip at 60 fps.

