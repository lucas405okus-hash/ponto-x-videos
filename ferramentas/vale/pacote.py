# Leva matrizes do numpy ao Godot: um .json com o índice e um .bin com os bytes.
import json, numpy as np
def grava(arq, d):
    idx, o = {}, 0
    with open(arq + ".bin", "wb") as f:
        for k, v in d.items():
            if isinstance(v, np.ndarray):
                v = v.astype(np.float32) if v.dtype.kind == "f" else (v if v.dtype == np.uint8 else v.astype(np.int32)); b = np.ascontiguousarray(v).tobytes(); idx[k] = {"t": v.dtype.str[1:], "o": o, "n": len(b), "f": list(v.shape)}; f.write(b); o += len(b)
            else: idx[k] = {"v": v}
    json.dump(idx, open(arq + ".json", "w"))
def le(arq):
    b = open(arq + ".bin", "rb").read(); j = json.load(open(arq + ".json")); return {k: np.frombuffer(b, "<" + v["t"], offset=v["o"], count=v["n"] // np.dtype(v["t"]).itemsize).reshape(v["f"]) if "t" in v else v["v"] for k, v in j.items()}
