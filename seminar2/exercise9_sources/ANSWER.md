# GOP Explorer · Reference Draft

All four versions of the clip had 240 frames. Raising `g` from 48 to 120 spaced out the I-frames from 2 to 5 seconds and made the file smaller. I-frames take up more space because they are decoded on its own. Raising `bf` from 2 to 3 let the encoder use more B-frames. These can use frames on both sides as references and took up less space on average than P-frames, which use earlier frames.
