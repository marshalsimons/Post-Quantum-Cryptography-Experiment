# ML-DSA-65 TLS 1.3 Authentication Performance Compared Against RSA-2048

## General Information

- **Author:** Marshal Simons
- **Date:** 12/06/2026
- **Description:** This presentation covers the difference between the classical encryption algorithm RSA and the new post-quantum standard ML-DSA by performing key quantitative measurements on the TLS 1.3 handshake.
- **GitHub Repo:** [Post-Quantum-Cryptography-Experiment](https://github.com/marshalsimons/Post-Quantum-Cryptography-Experiment/blob/main/README.md)
- **Presentation:** [Post-Quantum Cryptography Experiment Presentation (11:45)](https://youtu.be/k4P8K3_P_A4)
  - Correction: HQC is a backup to ML-KEM, and SLH-DSA is a backup to ML-DSA. The signature size increase applies to both ML-DSA and SLH-DSA.

## Why You Should Care

A sufficiently powered quantum computer will break the RSA encryption algorithm by utilizing Shor’s algorithm for finding the prime factors of large numbers. While there is still uncertainty about when a computer with the capability will arrive, current threats like harvest now, decrypt later allow malicious attackers to gather encrypted data in hopes of decrypting at a later date when the capabilities become available. As a result, the National Institute of Standards and Technology has worked for nearly the last decade to develop new standards as a replacement. In 2024, ML-DSA was selected in FIPS 204 as the prime replacement for RSA signatures, with SLH-DSA (FIPS 205) as a backup. ML-DSA relies on the computationally hard problem of lattice-based cryptography rather than factoring, which is not currently vulnerable to quantum attacks. While recent reports suggest that researchers have found an attack vector against lattice-based cryptography, the methods utilized are theoretical and do not pose a current threat to the cryptographic family. However, network defenders and policymakers should analyze the risk of waiting to migrate to newer standards while also understanding the additional overhead required to maintain availability on their systems.

A critical networking difference between RSA and ML-DSA is the increase in both public key and signature sizes. RSA-2048, the previous standard choice, had public key and signature sizes of 256 bytes each, while ML-DSA-65 has 1,952 and 3,309 bytes, respectively. Notably, both ML-DSA sizes exceed a standard MTU of 1,500 bytes for Layer 2 traffic on both Ethernet and 802.11 mediums. As a result, data exceeding the MTU is split into additional segments, leading to more traffic on the wire and reduced efficiency of networking devices. In this lab, I implemented a TLS 1.3 handshake between Alice and Bob to measure the differences in completion time and segment count for each handshake. I ran a simulation of 10,000 iterations split between RSA-2048 and ML-DSA-65 using Python scripting to perform the quantitative measurements. This experiment resulted in a median increase of 0.76 ms (34.66%) for completion time and 4 additional segments (30.77%) per handshake. While networks with low latency are likely to absorb the overhead through infrastructure improvements, objects with high latency or that are resource-constrained may experience more profound degradation.

<p align="center">
<img width="527" height="433" alt="image" src="https://github.com/user-attachments/assets/a77a6d2e-f327-4e43-8914-f1735f5cbbf7" />
</p>


<p align="center">
<img width="353" height="438" alt="image" src="https://github.com/user-attachments/assets/5b22b99c-8ef2-40f8-badf-2d8011eb75cb" />
</p>



## Three Main Ideas

1. **Classical methods are weak in the quantum age.**
   - Factoring-based cryptography is a critical security risk that must be replaced with post-quantum alternatives to mitigate quantum threats. Shor’s algorithm breaks the RSA algorithm widely used in certificate signatures during authentication. By factoring the modulus in a certificate's public key, a malicious actor could derive the matching private key and compromise the authenticated channel.
2. **Modern replacements are not without their cost.**
   - Lattice-based cryptography is currently resistant to quantum threats but increases the sizes of public keys and signatures. Larger sizes that exceed the MTU cause fragmentation into additional segments, degrading performance of TLS 1.3 handshakes by nearly a third. Degraded performance on networking devices consumes additional resources and lowers the threshold for effective denial-of-service attacks.
3. **Resource-constrained devices pose the largest threat.**
   - Devices with limited compute resources that cannot be upgraded will be most vulnerable to additional overhead requirements. While ML-DSA made a measurable difference in TLS 1.3 handshake completion time and segment count, the backup, SLH-DSA, would likely cause even greater degradation. Network defenders and policymakers should test the performance of backup algorithms to analyze whether their devices can handle the migration, and plan to sunset those that cannot.

## Authorization and Legal Considerations

The research conducted in this lab does not inherently contain any authorization or legal considerations but could lead to serious consequences if specific assets were discovered to be more vulnerable than others. For example, while the increases may be negligible for most of our networks, older, more resource-constrained devices may not react as well. Turns out this question is actively being asked within the space community. Since we cannot physically modify hardware hundreds or thousands of miles above Earth, what they had when they launched is all they will have until decommissioned. However, we are currently still maintaining thousands of legacy devices well past their end of life. As a result, we have slower, resource-constrained systems that may struggle to adapt to modernization.

With the increased overhead of adopting critical new standards, the threshold of available resources can dwindle on older systems. This may leave them more vulnerable to denial-of-service attacks that consume their remaining resources. Attacking a satellite will require a heavier set of infrastructure that is more likely to be associated with military or government oversight. Additionally, a denial-of-service attack serves to reduce availability of a system rather than acquire information, leading to authorization falling under Title 10 or military functions for United States operations. Depending on the function a satellite provides, offensive operators could also violate the Law of Armed Conflict. If a satellite strictly provides civilian functionality such as weather tracking, it is not a lawful military target and will be seen a violation of international law.

## How To Run

1. Clone the repo onto a machine with Docker installed:
   ```bash
   git clone https://github.com/marshalsimons/Post-Quantum-Cryptography-Experiment.git
   ```
2. Open `config.py` and modify the iterations to your use case. The default is 10k, but at ~0.02 ms per iteration, a larger amount is efficient but introduces more errors. You can modify the sleep time in `client.py` to change the speed.
3. Move into the project directory and run the container:
   ```bash
   cd Post-Quantum-Cryptography-Experiment
   docker compose up -d --build
   ```
4. Check the progress using Docker logs or by launching an interactive shell. The script will output to the `bob-container` terminal, but the same data is stored in the Excel report.
   ```bash
   docker logs bob-container
   ```
5. The results are automatically generated inside the `bob-container` directory:
   ```bash
   cd bob-container
   wireshark capture.pcap
   libreoffice pqc_results.xlsx
   ```
6. Stand down the containers and remove them. Note that `docker system prune -a` also deletes other unused images, stopped containers, and networks on your machine.
   ```bash
   docker compose down
   docker system prune -a
   ```

## Conclusion, Limitations, and Future Directions

This experiment was intended as the beginning of a potential dissertation topic on vulnerabilities introduced by post-quantum cryptography on resource-constrained devices, with a focus on satellite communications. A basic TLS server was stood up to handle TLS 1.3 handshakes with a client using RSA-2048 and ML-DSA-65. Quantitative measurements were then taken to measure the change in handshake completion time and segment count. ML-DSA-65 was found to increase the overhead of a single TLS 1.3 handshake by 0.76 ms (34.66%) for completion time and 4 additional segments (30.77%).

A major limitation I encountered is variance, which I suspect was caused by my environment and a high error rate. The difference between the average and median values suggests the measurements may not be concrete and require additional safeguards to ensure accuracy. Additionally, of the 10,000 connections launched, only 82.54% were counted as completed, which I suspect is due to the speed at which the script creates new connections.

I plan to continue this research by applying satellite communication variables to assess post-quantum performance and how it affects satellites' resistance to denial-of-service attacks. By introducing the approximate latency and error rates that satellite communications encounter, the variance between cryptographic algorithms may shift negatively for defensive operators. I also plan on including SLH-DSA, as it currently stands as the fallback should lattice-based cryptography be compromised. As another option, I may move from signature authentication to key encapsulation by comparing ECDH to its primary replacement, ML-KEM, and the backup, HQC.

## Additional Resources
- [NIST Federal Information Processing Standards 203](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.203.pdf)
- [IETF RFC 9958: Post-Quantum Cryptography for Engineers](https://www.rfc-editor.org/rfc/rfc9958.html)
- [Comparative Study of Cryptographic Algorithms in Post Quantum Computing Landscape](https://ieeexplore.ieee.org/document/10810828)



