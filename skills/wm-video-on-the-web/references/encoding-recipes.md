# Encoding recipes

All commands below were run successfully with ffmpeg 6.x. Encoders such as `libx264`, `libvpx-vp9` and `libsvtav1` depend on your ffmpeg build: run `ffmpeg -encoders | grep -E "264|vp9|av1"` to check.

## Contents
1. Universal MP4 (H.264)
2. WebM (VP9)
3. AV1
4. Posters
5. Trim, scale and frame rate
6. GIF to video
7. Strip or add audio
8. HLS for longer videos
9. Choosing CRF and checking results

## 1. Universal MP4 (H.264)

```
ffmpeg -i in.mov -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -movflags +faststart -an \
       -vf "scale='min(1280,iw)':-2" out.mp4
```

`-pix_fmt yuv420p` for Safari/iOS; `+faststart` moves the index to the start; `-an` removes audio; `scale=...:-2` keeps even dimensions.

## 2. WebM (VP9)

```
ffmpeg -i in.mov -c:v libvpx-vp9 -b:v 0 -crf 34 -row-mt 1 -an out.webm
```

Lower quality number means higher quality. Often much smaller than H.264 for flat graphics.

## 3. AV1

```
ffmpeg -i in.mov -c:v libsvtav1 -crf 38 -preset 8 -pix_fmt yuv420p -an out.mp4
```

Smallest files, slower encoding, and playback support varies by device: always provide an H.264 fallback source after it.

## 4. Posters

```
ffmpeg -ss 1 -i in.mp4 -frames:v 1 -q:v 3 poster.jpg
ffmpeg -i poster.jpg -c:v libwebp -quality 82 poster.webp
```

Pick a frame that represents the video and looks finished, not a mid-transition frame. For code-made scenes, render a specific time as the poster.

## 5. Trim, scale and frame rate

```
ffmpeg -i in.mp4 -ss 00:00:02 -t 3 -c:v libx264 -crf 24 -pix_fmt yuv420p -an trim.mp4     # start at 2 s, keep 3 s
ffmpeg -i in.mp4 -vf "scale=960:-2,fps=24" -c:v libx264 -crf 24 -pix_fmt yuv420p -an small.mp4
```

## 6. GIF to video

```
ffmpeg -i in.gif -movflags +faststart -pix_fmt yuv420p -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" out.mp4
```

Use `<video autoplay muted loop playsinline>` in place of `<img src="x.gif">`.

## 7. Strip or add audio

```
ffmpeg -i in.mp4 -c copy -an silent.mp4
ffmpeg -i in.mp4 -i music.m4a -c:v copy -c:a aac -b:a 128k -shortest with-audio.mp4
```

Only add audio for user-initiated players, with licensed material.

## 8. HLS for longer videos

```
ffmpeg -i in.mp4 -c:v libx264 -crf 24 -pix_fmt yuv420p -an -hls_time 6 -hls_playlist_type vod \
       -hls_segment_filename "seg_%03d.ts" index.m3u8
```

Real adaptive streaming needs several renditions (bitrate ladder) and a player library on browsers without native HLS; consider a video hosting service for that.

## 9. Choosing CRF and checking results

Start at CRF 22 to 24 (H.264) or 32 to 36 (VP9); raise until artefacts appear in flat colour areas or text, then step back one or two. Encode a sample of the hardest segment first. Verify:

```
python3 scripts/video_audit.py out.mp4 --max-mb 3
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt -show_entries format=duration,size -of default=nw=1 out.mp4
```
