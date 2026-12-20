import os
from itertools import compress

name = os.listdir('/input')[0]
d = open('/input/' + name, 'rb').read()
end = len(d)
while end and d[end - 1] in (10, 13):
    end -= 1

if end == 0:
    out = b'\n'
elif end == 1:
    out = d[:1] + b'1\n'
else:
    sample = d[:8192] if end > 8192 else d[:end]
    m = len(sample)
    x = int.from_bytes(sample, 'big')
    y = (x ^ (x >> 8)).to_bytes(m, 'big')
    runs = m - y.count(0)
    if runs == 1 and d.count(d[0:1], 0, end) == end:
        out = d[0:1] + str(end).encode() + b'\n'
    elif end > 3000 and m <= runs * 5 // 4:
        # Almost every run is a single letter: build the answer with
        # whole-buffer operations instead of a per-letter loop.
        d = d[:end]
        n = end
        x = int.from_bytes(d, 'big')
        y = (x ^ (x >> 8)).to_bytes(n, 'big')
        if y.count(0) == 0:
            out = bytearray(2 * n + 1)
            out[:2 * n:2] = d
            out[1:2 * n:2] = b'1' * n
            out[-1] = 10
        else:
            start = y.translate(b'\x00' + b'\x01' * 255)
            rep = int.from_bytes(y.translate(b'\x01' + b'\x00' * 255), 'big')
            total = 0
            term = rep
            steps = 0
            while term and steps < 9:
                total += term
                term &= term >> 8
                steps += 1
            if term:
                out = None
            else:
                digits = total.to_bytes(n, 'big').translate(
                    bytes(range(49, 256)) + bytes(range(49)))
                letters = bytes(compress(d, start))
                digs = bytes(compress(digits, start[1:] + b'\x01'))
                r = len(letters)
                out = bytearray(2 * r + 1)
                out[:2 * r:2] = letters
                out[1:2 * r:2] = digs
                out[-1] = 10
        if out is None:
            runs = 0  # fall through to the plain loop below
    else:
        out = None
    if out is None:
        buf = bytearray()
        prev = d[0]
        cnt = 1
        ap = buf.append
        ex = buf.extend
        for c in d[1:end]:
            if c == prev:
                cnt += 1
            else:
                ap(prev)
                if cnt < 10:
                    ap(48 + cnt)
                else:
                    ex(str(cnt).encode())
                prev = c
                cnt = 1
        ap(prev)
        if cnt < 10:
            ap(48 + cnt)
        else:
            ex(str(cnt).encode())
        ap(10)
        out = buf

open('/output/' + name[:-3] + '.out', 'wb').write(out)
