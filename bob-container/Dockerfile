FROM ubuntu:26.04
#Librarires needed for the Ubuntu containers,

RUN apt-get update && apt-get install -y \
    iputils-ping tcpdump iproute2 \
    python3 python3-pip && \
    pip3 install scapy openpyxl --break-system-packages 

WORKDIR /lab

COPY client.py /lab/client.py

#Lauches a pas of the experiment and keeps the container alive.
CMD ["sh", "-c", "python3 /lab/client.py; tail -f /dev/null"]


