import subprocess, json, sys
import numpy as np
SRC = "clips/pro_001b/renders/pro_001b_v3.mp4"
TARGET_I, TARGET_TP, TARGET_LRA = -13.7, -1.5, 11.0
first = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",SRC,"-af",f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json","-f","null","-"],capture_output=True,text=True,errors="replace").stderr
m = json.loads(first[first.rindex("{"):first.rindex("}")+1])
print({k: m[k] for k in ("input_i","input_tp","input_lra","target_offset","normalization_type")})
ln = (f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
stages = {
 "A_loudnorm": ln + ",aresample=48000",
 "B_limiter": ln + ",aresample=192000,alimiter=limit=0.708:attack=5:release=80:level=false,aresample=48000",
}
def dump(flt):
    raw = subprocess.run(["ffmpeg","-v","error","-i",SRC,"-vn","-af",flt,"-ar","48000","-f","f32le","-"],capture_output=True,check=True).stdout
    a = np.frombuffer(raw,dtype=np.float32).reshape(-1,2)
    return a
for name, flt in stages.items():
    a = dump(flt)
    w = a[int(.28*48000):int(.34*48000)]
    print(name, "global peak L/R dB:", [round(20*np.log10(np.abs(a[:,c]).max()+1e-9),2) for c in (0,1)],
          "| window .28-.34 L/R dB:", [round(20*np.log10(np.abs(w[:,c]).max()+1e-9),2) for c in (0,1)])
