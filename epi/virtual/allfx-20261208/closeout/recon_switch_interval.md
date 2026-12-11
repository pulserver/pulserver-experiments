| run | volume TR (s) | receive busy per volume (s) | solve per volume (s) | blocked on the worker per volume (s) | solve overlapped by receive | latency submit to image (s) | max backlog | receive() mean ms, no solve / during solve |
|---|---|---|---|---|---|---|---|---|
| switch 0.005 s, free | 1.64 | 2.30 | 0.62 | 0.00 | 0.67 | 0.62 | 2 | 0.68 / 3.30 |
| switch 0.005 s, paced | 1.64 | 2.33 | 0.62 | 0.00 | 0.81 | 0.62 | 2 | 0.68 / 3.28 |
| switch 0.001 s, free | 1.64 | 2.31 | 0.65 | 0.00 | 0.63 | 0.72 | 2 | 0.67 / 3.31 |
| switch 0.001 s, paced | 1.64 | 2.21 | 0.61 | 0.00 | 0.55 | 0.70 | 2 | 0.69 / 3.26 |
| switch 0.0002 s, free | 1.64 | 2.24 | 0.60 | 0.00 | 0.74 | 0.82 | 2 | 0.68 / 3.26 |
| switch 0.0002 s, paced | 1.64 | 2.33 | 0.68 | 0.00 | 0.62 | 0.75 | 2 | 0.69 / 3.34 |
