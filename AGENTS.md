# pulserver-experiments — agent instructions

Public repository: simulation harnesses only. Nothing vendor-specific (scanner-side files, product limits or tables),
no coil model of a specific product, no unpublished project material, no data files or credentials.

Rule 1: never reimplement what bartorch or blochsim provide (FFT, solvers, SENSE, NUFFT, coil compression, coil maps,
GRAPPA/SPIRiT, partial Fourier, wavelets, Bloch/EPG simulation). Call BART only through bartorch's Python API. A missing
routine goes upstream to bartorch or blochsim first. Each run report names the bartorch and blochsim calls it used.
