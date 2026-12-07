# ML-DSA-65 TLS 1.3 Authentication Performance Compared Against RSA-2048

## General Information

- **Author:** Marshal Simons
- **Date:** 12/06/2026
- **Description:** This presentation covers the difference between the classical encryption algorithm RSA and the new post-quantum standard ML-DSA by performing key quantitative measurements on the TLS 1.3 handshake.

## Why You Should Care

A sufficiently powered quantum computer will break the RSA encryption algorithm by utilizing Shor's algorithm for finding factors of large primes. While there is still uncertainty on when a computer with the capability will arrive, current threats like harvest now, decrypt later allow malicious attackers to gather encrypted data in hopes of decrypting it at a later date when the capabilities become available. As a result, the National Institute of Standards and Technology has worked for nearly the last decade to develop new standards as a replacement. In 2024, ML-DSA was selected in FIPS-204 as the prime replacement for RSA, with a backup HQC under review at the time of writing. ML-DSA relies on the computationally hard problem of lattice-based cryptography rather than factoring, which is not currently vulnerable to quantum attacks. While recent reports suggest that researchers have found an attack vector against lattice-based cryptography, the methods utilized are theoretical and do not pose a current threat to the cryptographic family.

A critical networking difference between RSA and ML-DSA is the increase in both public key and signature sizes. RSA-2048, the previous standard choice, has a public key and signature size of 256 bytes each, while ML-DSA has 1,952 and 3,309 bytes respectively. Notably, ML-DSA's sizes both exceed a standard MTU of 1,500 bytes for Layer 2 traffic on both Ethernet and 802.11 mediums. As a result, packets exceeding the MTU will be segmented into additional TCP segments, leading to more traffic on the wire and reduced efficiency of networking devices. In this lab, I implemented a TLS 1.3 handshake between Alice and Bob to measure the differences in completion time and segment count for each handshake. I ran a simulation of 10,000 iterations split between RSA-2048 and ML-DSA-65, using Python scripting to perform the quantitative measurements. This experiment resulted in a median increase of 0.76ms, or 34.66%, for completion time, and 4 additional segments, or 30.77%, per handshake. While terrestrial networks with low latency are likely to absorb the overhead through infrastructure improvements, satellite links with high latency may introduce more profound degradations.

## Three Main Ideas

1. Factor-based cryptography, including RSA, is a critical security risk that must be replaced with post-quantum alternatives to mitigate quantum threats.
2. Lattice-based cryptography is currently resistant to quantum threats but increases the key sizes of signatures and public keys.
3. Larger key sizes that lead to MTU exceedance cause fragmentation into additional segments, degrading the performance of TLS 1.3 handshakes by nearly a third.

## Future Direction

I plan to continue this research by applying satellite communication variables to assess post-quantum performance and how it affects satellite resistance to denial-of-service attacks. Additionally, I plan on including HQC, as it currently stands as the fallback should lattice-based cryptography be compromised.

## Additional Resources

- [NIST Federal Information Processing Standard 203](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf)
- [IETF Post-Quantum Cryptography for Engineers](https://www.ietf.org/archive/id/draft-ar-pquip-pqc-engineers-03.html)
- [Comparative Study of Cryptographic Algorithms in Post Quantum Computing Landscape](https://ieeexplore.ieee.org/document/10810828/authors#authors)
