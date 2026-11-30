import subprocess
from pathlib import Path


def compare_subsampling(image, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for sampling in ("444", "422", "420", "411"):
        pixel_format = f"yuv{sampling}p"
        subprocess.run([
            "ffmpeg", "-y", "-filter_threads", "1", "-i", str(image),
            "-vf", f"format={pixel_format}", "-pix_fmt", pixel_format,
            "-frames:v", "1", str(output_dir / f"out{sampling}.jpg"),
        ], check=True)


def extract_planes(image, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for plane in ("Y", "U", "V"):
        subprocess.run([
            "ffmpeg", "-y", "-filter_threads", "1", "-i", str(image),
            "-vf", f"format=yuv444p,extractplanes={plane.lower()}",
            "-frames:v", "1", str(output_dir / f"{plane}.png"),
        ], check=True)


def blur_chroma(output_dir):
    output_dir = Path(output_dir)
    for plane in ("U", "V"):
        subprocess.run([
            "ffmpeg", "-y", "-i", str(output_dir / f"{plane}.png"),
            "-vf", "gblur=sigma=20", "-frames:v", "1",
            str(output_dir / f"{plane}_blur.png"),
        ], check=True)

    subprocess.run([
        "ffmpeg", "-y", "-filter_complex_threads", "1",
        "-i", str(output_dir / "Y.png"),
        "-i", str(output_dir / "U_blur.png"),
        "-i", str(output_dir / "V_blur.png"),
        "-filter_complex", "[0:v][1:v][2:v]mergeplanes=0x001020:yuv444p",
        "-frames:v", "1", str(output_dir / "blur_chroma.png"),
    ], check=True)


def blur_luma(output_dir):
    output_dir = Path(output_dir)
    blurred_y = output_dir / "Y_blur.png"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(output_dir / "Y.png"), "-vf", "gblur=sigma=20",
        "-frames:v", "1", str(blurred_y),
    ], check=True)

    subprocess.run([
        "ffmpeg", "-y", "-filter_complex_threads", "1",
        "-i", str(blurred_y),
        "-i", str(output_dir / "U.png"),
        "-i", str(output_dir / "V.png"),
        "-filter_complex", "[0:v][1:v][2:v]mergeplanes=0x001020:yuv444p",
        "-frames:v", "1", str(output_dir / "blur_luma.png"),
    ], check=True)



def change_chroma_sampling(image, output, sampling):
    pixel_format = f"yuvj{sampling.replace(':', '')}p"
    subprocess.run([
        "ffmpeg", "-filter_threads", "1", "-i", str(image),
        "-frames:v", "1", "-c:v", "mjpeg", "-pix_fmt", pixel_format,
        "-update", "1", str(output),
    ], check=True)
