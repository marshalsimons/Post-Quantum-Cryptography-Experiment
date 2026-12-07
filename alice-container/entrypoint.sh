#!/bin/bash

#Makes new certs for each build, will overwrite existing directory.
mkdir -p  /certs

#RSA 2048 using factor based cryptograhy
openssl req -x509 -newkey rsa:2048 -nodes \
    -keyout /certs/rsa.key -out /certs/rsa.crt \
    -subj "/CN=alice-container" -days 365 && \ 

#ML-DSA-65 using lattice based cryptograhy  
openssl req -x509 -newkey ML-DSA-65 -nodes \
    -keyout /certs/mldsa.key -out /certs/mldsa.crt \
    -subj "/CN=alice-container" -days 365

exec "$@"