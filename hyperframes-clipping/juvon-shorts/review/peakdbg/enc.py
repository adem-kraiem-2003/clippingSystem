import subprocess, json
SRC = "../../clips/pro_001b/renders/pro_001b_v3.mp4"
m = json.loads(subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",SRC,"-af","loudnorm=I=-13.7:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True,errors="replace").stderr.rsplit("{",1)[1].join(["{",""]).rsplit("}",1)[0] + "}")
flt = (f"loudnorm=I=-13.7:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
       f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=192000,"
       "alimiter=limit=0.708:attack=5:release=80:level=false,aresample=48000")
subprocess.run(["ffmpeg","-hide_banner","-v","error","-y","-i",SRC,"-vn","-af",flt,"-ar","48000","-c:a","pcm_f32le","stageB.wav"],check=True)
def tp(path):
    out = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",path,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True,errors="replace").stderr
    t = out[out.rindex("Summary:"):]
    return float(t.split("I:")[1].split("LUFS")[0]), float(t.split("Peak:")[1].split("dBFS")[0])
print("wav", tp("stageB.wav"))
variants = {
 "aac192_default": ["-c:a","aac","-b:a","192k"],
 "aac256": ["-c:a","aac","-b:a","256k"],
 "aac320": ["-c:a","aac","-b:a","320k"],
 "aac192_msoff": ["-c:a","aac","-b:a","192k","-aac_ms","0"],
 "aac192_fast": ["-c:a","aac","-b:a","192k","-aac_coder","fast"],
 "aac192_anmr": ["-c:a","aac","-b:a","192k","-aac_coder","anmr","-strict","-2"],
 "aac192_pns0": ["-c:a","aac","-b:a","192k","-aac_pns","0"],
}
for k, a in variants.items():
    subprocess.run(["ffmpeg","-hide_banner","-v","error","-y","-i","stageB.wav",*a,f"{k}.m4a"],check=True)
    print(k, tp(f"{k}.m4a"))
