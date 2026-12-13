| row | precision | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|---|
| v8b direct, mg exposure 1.137 (primary: larger stock value) | mixed | strong | 1.41c | 1.37c | 0.96c | 1.00c | 1.01b | 1.33b | 1.80l |
| v8b direct, mg exposure 1.137 (primary: larger stock value) | mixed | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c | 1.37c |
| v8b direct, mg exposure 1.137 (primary: larger stock value) | FP64 | strong | 1.10c | 1.09c | 0.86c | 0.91c | 0.97b | 1.30b | 1.78l |
| v8b direct, mg exposure 1.137 (primary: larger stock value) | FP64 | weak | 1.08c | 1.08c | 1.08c | 1.09c | 1.09c | 1.09c | 1.09c |
| sens.: mg exposure 1.084 (other machine) | mixed | strong | 1.41c | 1.37c | 0.96c | 1.00c | 1.02b | 1.34b | 1.83b |
| sens.: mg exposure 1.084 (other machine) | mixed | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c | 1.37c |
| sens.: mg exposure 1.084 (other machine) | FP64 | strong | 1.10c | 1.09c | 0.86c | 0.91c | 0.98b | 1.31b | 1.81b |
| sens.: mg exposure 1.084 (other machine) | FP64 | weak | 1.08c | 1.08c | 1.08c | 1.09c | 1.09c | 1.09c | 1.09c |
| sens.: mg exposure 1.224 (largest single round) | mixed | strong | 1.41c | 1.37c | 0.96c | 1.00c | 1.00b | 1.30b | 1.74l |
| sens.: mg exposure 1.224 (largest single round) | mixed | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c |
| sens.: mg exposure 1.224 (largest single round) | FP64 | strong | 1.10c | 1.09c | 0.86c | 0.91c | 0.96b | 1.27b | 1.72l |
| sens.: mg exposure 1.224 (largest single round) | FP64 | weak | 1.08c | 1.08c | 1.08c | 1.08c | 1.09c | 1.09c | 1.09c |
| sens.: mg exposure 2.0 (stress) | mixed | strong | 1.41c | 1.37c | 0.94c | 0.96c | 0.91b | 1.10b | 1.34l |
| sens.: mg exposure 2.0 (stress) | mixed | weak | 1.35c | 1.35c | 1.35c | 1.35c | 1.35c | 1.35c | 1.35c |
| sens.: mg exposure 2.0 (stress) | FP64 | strong | 1.10c | 1.08c | 0.85c | 0.88c | 0.88b | 1.08b | 1.33l |
| sens.: mg exposure 2.0 (stress) | FP64 | weak | 1.07c | 1.08c | 1.08c | 1.08c | 1.08c | 1.08c | 1.08c |
| v8 direct as published, FFT exposure 1.596 | mixed | strong | 1.41c | 1.37c | 0.95c | 0.98c | 0.96b | 1.20b | 1.52l |
| v8 direct as published, FFT exposure 1.596 | mixed | weak | 1.35c | 1.35c | 1.36c | 1.36c | 1.36c | 1.36c | 1.36c |
| v8 direct as published, FFT exposure 1.596 | FP64 | strong | 1.10c | 1.08c | 0.85c | 0.89c | 0.92b | 1.17b | 1.51l |
| v8 direct as published, FFT exposure 1.596 | FP64 | weak | 1.08c | 1.08c | 1.08c | 1.08c | 1.08c | 1.08c | 1.09c |

(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED, network ASSUMED; suffix: dominant term of ours, c compute, l latency, b bandwidth)
mg latency exposure (interleaved inj20 pairs): lab-4 stock 1.137, d1 stock 1.084, d1 x16 1.033, lab-4 stock 100us 1.165, lab-4 x16 100us 1.098; pimpleFoam's exposure 0.989 (unchanged)
ours mixed strong, primary: latency share of T at each p: 0.00, 0.01, 0.02, 0.05, 0.14, 0.27, 0.44
