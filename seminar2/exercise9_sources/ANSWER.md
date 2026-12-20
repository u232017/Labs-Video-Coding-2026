# Exercise 9 · GOP Explorer

As seen in theory, an I-frame stores a complete picture on its own. A P-frame use parts of a previous picture, while a B-frame use information from both previous and future pictures. The `-bf` option sets the maximum number of consecutive B-frames. When we increased `-bf` from 2 to 3, the video contained more B-frames and fewer P-frames, slightly reducing the file size from 328 KB to 322 KB.

The `-g` option sets the maximum number of frames in a Group of Pictures (GOP). At 24 fps, we got an I-frame every 2 seconds with `-g 48` and every 5 seconds with `-g 120`. Increasing `-g` from 48 to 120 made a bigger difference because the video only needed 2 I-frames instead of 5. The file size was then approximately 288 KB with `-bf 2` and 279 KB with `-bf 3`.

In conclusion, using more B-frames and fewer I-frames allowed us to achieve better compression and reduce the file size.