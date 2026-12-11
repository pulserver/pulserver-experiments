"""Top functions of a cProfile dump of one reconstruction, by cumulative time, pulserver/bartorch/torch frames only.

python profsum.py RECON.prof OUT.txt [N]
"""
import io
import pstats
import sys

prof, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 80
s = io.StringIO()
st = pstats.Stats(prof, stream=s)
st.sort_stats("cumulative").print_stats(r"pulserver|bartorch|torch/(fft|functional|nn)", n)
open(out, "w").write(s.getvalue())
print(s.getvalue()[:20000], flush=True)
