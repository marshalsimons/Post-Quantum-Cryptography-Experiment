FROM ubuntu:26.04

#Librarires needed for the Ubuntu containers,
RUN apt-get update && apt-get install -y \
    iputils-ping tcpdump iproute2 openssl \
    python3 python3-pip 

WORKDIR /lab

#Entrypoint.sh generates new certs for each build,
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
RUN /entrypoint.sh

ENTRYPOINT [ "/entrypoint.sh" ]

#Runs our server TLS script, 
CMD ["python3", "/lab/server.py"]
