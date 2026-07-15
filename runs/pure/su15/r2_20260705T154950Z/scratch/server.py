import sys, os, time, traceback
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gridenv

CMD = os.path.join(os.path.dirname(__file__), "cmd.py")
OUT = os.path.join(os.path.dirname(__file__), "out.txt")
SEQ = os.path.join(os.path.dirname(__file__), "seq.txt")

last_seq = -1

def write_out(text):
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)

write_out("SERVER READY")

while True:
    if os.path.exists(SEQ):
        try:
            with open(SEQ, "r", encoding="utf-8") as f:
                seq = int(f.read().strip())
        except Exception:
            seq = last_seq
        if seq != last_seq:
            last_seq = seq
            try:
                with open(CMD, "r", encoding="utf-8") as f:
                    code = f.read()
                buf = []
                loc = {"gridenv": gridenv, "print": lambda *a, **k: buf.append(" ".join(str(x) for x in a))}
                exec(compile(code, CMD, "exec"), loc, loc)
                write_out("\n".join(buf) + f"\n---SEQ {seq} DONE---")
            except Exception:
                write_out(traceback.format_exc() + f"\n---SEQ {seq} ERROR---")
    time.sleep(0.2)
