# ML-DSA-65 TLS 1.3 Authentication Performance Compared Against RSA-2048

## General Information
- Author: Marshal Simons
- Date: 12/06/2026
- Description: This presentation covers the difference between the classical encryption algorithm RSA and the new post-quantum standard ML-DSA by performing key quantitative measurements on the TLS 1.3 handshake.
- Link to Github Repo: <https://github.com/marshalsimons/Post-Quantum-Cryptography-Experiment/blob/main/README.md>
- Presentation: [Post Quantum Cryptography Experiment Presentation (11:45)](https://youtu.be/k4P8K3_P_A4)
   •	Correction, HQC is a backup to ML-KEM, SLH-DSA is a backup to ML-DSA. Mention of key size increase holds for both standards. 

## Why You Should Care

A sufficiently powered quantum computer will break the RSA encryption algorithm by utilizing Shor’s algorithm for finding factors of large primes. While there is still uncertainty on when a computer with the capability will arrive, current threats like harvest now, decrypt later allow malicious attackers to gather encrypted data in hopes of decrypting at a later date when the capabilities become available. As a result, the National Institute of Standard of Technology has worked for nearly the last decade to develop new standards as a replacement. In 2024, ML-DSA was selected in FIPS-204 as the prime replacement for RSA, and a backup HQC under review at the time of writing. ML-DSA relies on the computational hard problem of lattice-based cryptography rather than factoring, which is not currently vulnerable to quantum attacks. While recent reports suggest that researchers have found an attack vector against lattice-based cryptography, the methods utilized are theoretical and do not pose a current threat to the cryptographic family. However, network defenders and policymakers should analyze the risk of waiting to migrate to newer standards while also understanding the additional overhead required to maintain availability on their systems.

A critical networking difference between RSA and ML-DSA is the increase in both public key and signatures sizes. RSA-2048, the previous standard choice had a public key and signature size of 256 bytes each, while ML-DSA has 1,952 and 3,309 bytes respectively. Notably, ML-DSA sizes both exceed a standard MTU of 1,500 for layer 2 traffic for both ethernet and 802.11 mediums. As a result, packets exceeding the MTU will be fragmented into additional segments, leading to more traffic on the wire and reduced efficiently of networking devices. In this lab, I implemented a TLS 1.3 handshake between Alice and Bob with Alice to measure the differences in completion time and segment count for each handshake. I ran a simulation of 10,000 iterations split between RSA-2048 and ML-DSA-65 using python scripting to perform the quantitative measurements. This experiment resulted in a median increase of 0.76ms or 34.66% for completion time and 4 addition segments or 30.77% per handshake. While networks with low latency are likely to absorb the overhead through infrastructure improvements, objects with high latency or are resource-constrained may introduce more profound degradations.

<img width="527" height="433" alt="image" src="https://github.com/user-attachments/assets/70cf834e-3ffd-41a9-abdc-5dc88f27ea49" /><img width="353" height="438" alt="image" src="https://github.com/user-attachments/assets/6a76fff0-fc8d-4ed7-8a1d-d08712771a7f" />



## Three Main Ideas

1.	Classical methods are weak in the quantum age.
   •	Factor based cryptography is a critical security risk that must be replaced with post-quantum alternatives to mitigate quantum threats. Shor’s algorithm breaks the RSA algorithm widely used in certificate signatures during authentication. By deriving the factors of a public certificate, a malicious actor could generate the matching private certificate compromise the authenticated channel.
2.	Modern replacements are not without their cost.
   •	Lattice-based cryptography is currently resistance to quantum threats but increases the key sizes of signatures and public keys. Larger key sizes that lead to MTU exceedances cause fragmentation into additional segments, degrading performance of TLS 1.3 handshakes by nearly a third. Degraded performance on networking devices consumes additional resources and lowers the threshold for effective denial of service attacks.
3.	Resource constrained devices pose the largest threat.
   •	Devices with limited compute resources unable to be upgraded will be most vulnerable to additional overhead requirements. While ML-DSA provided a measurable difference to TLS 1.3 handshake connection time and segments, the backup of SLH-DSA would result in even more profound degradation. Network defenders and policy makers should test the performance of backup algorithms to analyzed if their devices can accept the migration, else be removed from service.


## Authorization and Legal Considerations

The research in conducted in this lab does not inherently contain any authorization or legal considerations but could lead to serious consequences if specific assets were discovered to be more vulnerable than others. For example, while the increases may be negligible for most of our networks, older, more resource constrained devices may not react as well. Turns out, this question is actively being asked within the space community. Since we cannot physically modify hardware hundreds or thousands of miles above earth, what they had when they launched is all they will have until decommissioned. However, we are currently still maintaining thousands of legacy devices well past their end of life. As a result, we have slower resource constrained systems who may struggle to adapt to modernization.

With an increase overhead adopting critical new standards, the threshold of available resources can dwindle on older systems. This may leave them more vulnerable to denial-of-service attacks by consuming the remaining availability of their resources. Attacking a satellite will require a heavier set of infrastructure that is more likely to be associated with military or government oversight. Additionally, a denial-of-service attack serves to reduce availability of a system rather than acquire information, leading to authorization falling under Title 10 for United States operations. Additionally, depending on the function a satellite provides, offensive operators could violate the Law of Armed Conflict. If a satellite strictly provides civilian functionality such as GPS or weather tracking, they are not a lawful military target.

## How To Run

1. Clone the repo onto a machine with Docker installed:
   ```bash
   git clone https://github.com/marshalsimons/Post-Quantum-Cryptography-Experiment.git
   ```
2. Open `config.py` and modify the iterations to your use case. Default is 10k, but at ~0.02ms per iteration a larger amount is efficient but introduces more errors. You can modify the sleep time in `client.py` to change the speed.
3. Move into the directory and run the container:
   ```bash
   cd Post-Quantum-Cryptography-Experiment
   docker compose up -d --build
   ```
4. Check the progress using Docker logs or launching an interactive shell. The script outputs to the `bob-container` terminal, and the same data is stored in the Excel report:
   ```bash
   docker logs bob-container
   ```
5. Results are automatically generated inside the `bob-container` directory:
   ```bash
   cd bob-container
   wireshark capture.pcap
   libreoffice pqc_results.xlsx
   ```
6. Stand down the containers and remove them:
   ```bash
   docker compose down
   docker system prune -a
   ```

## Conclusion, Limitations, and Future Directions

This experiment was intended as the beginning of a potential dissertation topic of vulnerabilities introduced by post-quantum cryptography on resource-constrained devices with a focus on satellite communications. A basic TLS server was stood up to handle TLS 1.3 handshakes with a client using RSA-2048 and ML-DSA-65. Quantitative measurements were then taken to measure the change in handshake completion and segments count. ML-DSA-65 was found to increase the overhead of a single TLS 1.3 handshake by 0.76ms or 34.66% for completion time and 4 addition segments or 30.77%.

A major limitation I encountered is variance I suspect caused by my environment and high amounts of error rate. The difference between the average and median values suggest the measurements may not be concrete and require additional safeguards to ensure accurate measurements. Additionally, Of the 10,000 connections launched only 82.54% were counted as completed, which I suspect is due to the speed at which the script creates new connections.

I plan to continue this research by applying satellite communication variables to assess post-quantum performance and how it affects satellites resistance to denial-of-service attacks. By introducing approximate latency and error rate satellite communications encounter, the variance between cryptographic algorithms may shift negatively for defensive operators. Additionally, I also plan on including HQC as it currently stands as the fallback should lattice based cryptography be compromised. As another option, I may move from signature authentication to key-encapsulation mechanism by comparing ECDH and ML-KEM.

## Additional Resources

- [NIST Federal Information Processing Standards 204](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf)
- [IETF Post-Quantum Cryptography for Engineers](https://www.ietf.org/archive/id/draft-ar-pquip-pqc-engineers-03.html)
- [Comparative Study of Cryptographic Algorithms in Post Quantum Computing Landscape](https://ieeexplore.ieee.org/document/10810828/authors#authors)
