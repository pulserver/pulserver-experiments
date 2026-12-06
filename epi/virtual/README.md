# EPI virtual-scan harness

`harness.py` designs a chain with pypulseqpp, imports it through the pulserver host, plays it on a BrainWeb phantom in
pulserver's virtual scanner (blochsim spin physics, bartorch transforms) and writes raw MRD for any reconstruction plugin.
`fovguard.py` refuses a run whose head, fat shift or distortion comes within the margin of the FOV edge; `shim.py` adds
synthetic air cavities to the field; `ribbon.py` and `subz.py` set through-slice sampling.

Options are environment variables (`FIELD`, `MOTION`, `GIRF`, `PHYSIO`, `SIMNOISE`, ...). Inputs that are data files
(`TXMAP` transmit maps, `COILMAP` receive maps, `NOISECOV` noise covariance, `B0MAP`) are not in this repository; without
them the harness uses pulserver's built-in receive model and no transmit map.
