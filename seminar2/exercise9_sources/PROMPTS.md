# Seminar 2 · Exercise 9 · GOP explorer

## Prompt utilizado

> vale haz una nueva carpeta que se llame exercise9_sources donde crearas otro prompts.md donde incluiras los prompts respectivos del ejercicio y vas a hacer esto **9) GOP explorer**
>
> - Create an endpoint that returns the **frame type sequence** (I / P / B) and the size of each frame
> - Encode BBB with different **`-g`** and **`-bf`** values and compare
> - Explain what you see in **one paragraph, written by you, without AI**
>
> **Deliver: JSON or chart + your own paragraph**

## Resultados

[gop_comparison.json](gop_comparison.json) contiene las respuestas de `POST /video/gop` y los resúmenes de las cuatro codificaciones. El endpoint acepta un archivo en el campo multipart `video`. La secuencia y la lista de fotogramas siguen el orden de presentación. Cada `size_bytes` es el tamaño codificado en bytes que devuelve FFprobe.

| `-g` | `-bf` | I | P | B | Total de bytes de vídeo | Tamaño del MP4 (bytes) |
|---:|---:|---:|---:|---:|---:|---:|
| 24 | 0 | 10 | 230 | 0 | 382 956 | 384 961 |
| 24 | 3 | 10 | 120 | 110 | 360 142 | 363 517 |
| 96 | 0 | 3 | 237 | 0 | 319 638 | 321 615 |
| 96 | 3 | 3 | 125 | 112 | 295 644 | 298 991 |

Para reproducir la comparación, ejecuta este comando desde la raíz del repositorio con cada par de valores de la tabla y sube el MP4 resultante a `/video/gop` mediante Swagger en `/docs`.

```powershell
ffmpeg -ss 20 -i seminar2/bbb_mp4/BigBuckBunny_320x180.mp4 -t 10 -map 0:V:0 -an -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -sc_threshold 0 -g 24 -bf 0 bbb-g24-bf0.mp4
```
