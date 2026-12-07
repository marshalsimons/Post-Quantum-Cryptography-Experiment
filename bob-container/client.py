#!/usr/bin/env/python

#   Script to generate TLS 1.3 connections using classical and post-quantum cryptography.
#   Generates useful statisicts showing the additional overhead of ML-DSA on layer 4 traffic. 
#   Will add on during later projects by including HQC and satelittle communcation varialbes.
#   By: Marshal Simons 12/06/2026

#For the TLS connection
import socket, ssl               
#For sleep functions varialbes                                                                    
import time
#For data analysis
import statistics
#For background the packetsniffer and tcpdump
import subprocess, signal, threading
#For outputing the results into excel sheets
from openpyxl import Workbook
#For packetsniffing to calculate segments
from scapy.all import sniff, TCP, IP
#Confif file for central control of global variables
from config import HOST_IP, TOTAL_CONNECTIONS, RSA_PORT, MLDSA_PORT

#scapy process that gets backgrounded to sniff segments counts for each connection.
connections = {}
stopSniffing = False
def handlePacket(packet):
    if packet.haslayer(TCP) and packet.haslayer(IP):
        destPort = packet[TCP].dport
        sourcePort = packet[TCP].sport
        if destPort in (RSA_PORT, MLDSA_PORT):
            key = (packet[IP].dst, sourcePort, destPort)
        elif sourcePort in (RSA_PORT, MLDSA_PORT):
            key = (packet[IP].src, destPort, sourcePort)
        else:
            return
        connections[key] = connections.get(key, 0) + 1

#Function to do some rounding later to clean up the data.
def round2dec(row):
    return [round(x, 2) if isinstance(x, float) else x for x in row]

######################################### START PCAP DAEMON #########################################

#tcpdump backgrounded for wireshark catpures and analysis.
tcpdump = subprocess.Popen([
    "tcpdump", "-i", "any", "-U", 
    "tcp", "and", "(port", "8080", "or", "port", "8081)","-w", "/lab/capture.pcap"])
time.sleep(1)

######################################### START SNIFFING DAEMON #########################################

#Launches the scapy background process
sniffThread = threading.Thread(
    target = sniff,
    kwargs = {
        "iface": "eth0",
        "filter": f"tcp port {RSA_PORT} or tcp port {MLDSA_PORT}",
        "prn": handlePacket,
        "store": False,
        "stop_filter": lambda packet: stopSniffing
    }
)
sniffThread.daemon = True
sniffThread.start()
time.sleep(1)

######################################### START CONNECTIONS #########################################

#Creates the TLS context for the RSA connections. 
#We are using self-signed certificates and not checking them against a CA.
rsaContext = ssl.create_default_context(cafile="/certs/rsa.crt")                                     
rsaContext.check_hostname = False                                           
rsaContext.verify_mode = ssl.CERT_REQUIRED                                      

#Creates the TLS context for the ML-DSA connections
mldsaContext = ssl.create_default_context(cafile="/certs/mldsa.crt")                                     
mldsaContext.check_hostname = False                                             
mldsaContext.verify_mode = ssl.CERT_REQUIRED                                     

#Creates TLS connections to our server split evenly between the two primitives
times = []
for i in range(TOTAL_CONNECTIONS):
    if i < TOTAL_CONNECTIONS / 2:
        type = "RSA"
        port = RSA_PORT
        context = rsaContext
    else:
        type = "ML-DSA"
        port = MLDSA_PORT
        context = mldsaContext

    #Creating the TLS connection
    s = socket.socket()                                                       
    #Taking a start high resolution monotonic timestamp.
    startTime = time.perf_counter()
    tlsConnection = context.wrap_socket(s, server_hostname = HOST_IP)     
    tlsConnection.connect((HOST_IP, port))                                 
    #Taking a end high resolution monotonic timestamp.
    elapsedTime = time.perf_counter() - startTime
    #Storing the elapsed time in a list
    times.append((type, elapsedTime))

    #Progress tracking output to the terminal.
    percent = ((i + 1) / TOTAL_CONNECTIONS) * 100
    print(f"[+] Progress: {percent:.0f}%, Iteration: {i+1} ({type})", end='\r', flush=True)

    #Quick sleep that is roughly 2x the max duration I saw so request dont overlap.
    time.sleep(0.02)
    tlsConnection.close()                                                      

######################################### CALCULATE RESULTS #########################################

################################## TIME BASED ################################## 
#Time based results for median and mean. 
#Median is the primary source of information due to larger volume of outliers.
rsaTimes = [t for label, t in times if label == "RSA"]
rsaTimesAverage = sum(rsaTimes)/len(rsaTimes) * 1000
rsaTimesMedian = statistics.median(rsaTimes) * 1000

mldsaTimes = [t for label, t in times if label == "ML-DSA"]
mldsaTimesAverage = sum(mldsaTimes)/len(mldsaTimes) * 1000
mldsaTimesMedian = statistics.median(mldsaTimes) * 1000

timesAverageDifferance = mldsaTimesAverage - rsaTimesAverage
timesAverageDifferancePercent = ((mldsaTimesAverage - rsaTimesAverage) / rsaTimesAverage * 100)

timesMedianDifferance = mldsaTimesMedian - rsaTimesMedian
timesMedianDifferancePercent = ((mldsaTimesMedian - rsaTimesMedian) / rsaTimesMedian * 100)

print("\n\nResults based on time per handshake:")
print(" RSA TLS handshake time:")
print(f"  Average: {rsaTimesAverage:.2f}ms")
print(f"  Median: {rsaTimesMedian:.2f}ms")
print(" ML-DSA TLS handshake time:")
print(f"  Average: {mldsaTimesAverage:.2f}ms")
print(f"  Median: {mldsaTimesMedian:.2f}ms")
print(" ML-DSA performance cost on time:")
print("  Average:")
print(f"   {timesAverageDifferance:.2f}ms")
print(f"   {timesAverageDifferancePercent:.2f}%")
print("  Median:")
print(f"   {timesMedianDifferance:.2f}ms")
print(f"   {timesMedianDifferancePercent:.2f}%")

################################## CONNECTION BASED ################################## 
#Connection based results for median and mean. 
#Median is the primary source of information due to larger volume of outliers.
rsaConnsList = [count for (ip, cport, sport), count in connections.items() if sport == RSA_PORT]
mldsaConnsList = [count for (ip, cport, sport), count in connections.items() if sport == MLDSA_PORT]

rsaConnsLength = len(rsaConnsList)
rsaConnsAverage = sum(rsaConnsList) / len(rsaConnsList)
rsaConnsMedian = statistics.median(rsaConnsList)

mldsaConnsLength = len(mldsaConnsList)
mldsaConnsAverage = sum(mldsaConnsList) / len(mldsaConnsList)
mldsaConnsMedian = statistics.median(mldsaConnsList)

connsAverageDifferance = mldsaConnsAverage - rsaConnsAverage
connsAverageDifferancePercent = ((mldsaConnsAverage - rsaConnsAverage) / rsaConnsAverage * 100)

connsMedianDifferance = mldsaConnsMedian - rsaConnsMedian
connsMedianDifferancePercent = ((mldsaConnsMedian - rsaConnsMedian) / rsaConnsMedian * 100)

print("\nResults based on number of segments:")
print(" Connection info:")
print(f"  RSA connections captured: {rsaConnsLength}")
print(f"  ML-DSA connections captuered: {mldsaConnsLength}")
print(f"  Total connections catpured: {rsaConnsLength + mldsaConnsLength}/{TOTAL_CONNECTIONS}")
print(f" RSA segment count:")
print(f"  Average: {rsaConnsAverage:.0f}")
print(f"  Median: {rsaConnsMedian}")
print(f" ML-DSA segment count:")
print(f"  Average: {mldsaConnsAverage:.0f}")
print(f"  Median: {mldsaConnsMedian}")
print(" ML-DSA performance costs on connections:")
print("  Average:")
print(f"   {connsAverageDifferance:.0f} additional segments")
print(f"   {connsAverageDifferancePercent:.2f}% change")
print("  Median:")
print(f"   {connsMedianDifferance:.0f} additional segments")
print(f"   {connsMedianDifferancePercent:.2f}% change")

######################################### OUTPUT RESULTS TO EXCEL #########################################
#Saving our results to exec for a more poratable file and easy table generation.
outfile = ("/lab/pqc_results.xlsx")
print(f"\n[+] Saving Work to {outfile}")
workbook = Workbook()
sheet1 = workbook.active
sheet1.title = "Handshake Times"
sheet1.append(["Connection", "Type", "Time (MS)"])
for i, (label, t) in enumerate(times, 1):
    sheet1.append(round2dec([i, label, t * 1000]))

sheet2 = workbook.create_sheet("Segment Counts")
sheet2.append(["Connection", "Type", "Segment Count"])
for i, ((ip, cport, sport), count) in enumerate(connections.items(), 1):
    sheet2.append([i, "RSA" if sport == RSA_PORT else "ML-DSA", count])

sheet3 = workbook.create_sheet("Summary")
sheet3.append(["Metric", "RSA-2048", "ML-DSA-65", "Change", "Percent Change"])
sheet3.append(round2dec(["Average Handshake (ms)", rsaTimesAverage, mldsaTimesAverage, timesAverageDifferance, timesAverageDifferancePercent]))
sheet3.append(round2dec(["Median Hadnsahe (ms)", rsaTimesMedian, mldsaTimesMedian, timesMedianDifferance, timesMedianDifferancePercent]))
sheet3.append(round2dec(["Average Handshake Segments", rsaConnsAverage, mldsaConnsAverage, connsAverageDifferance, connsAverageDifferancePercent]))
sheet3.append(round2dec(["Median Handshake Segments", rsaConnsMedian, mldsaConnsMedian, connsMedianDifferance, connsMedianDifferancePercent]))
workbook.save(outfile)
print(f"[+] {outfile} saved!")

#5 second sleep to allow tcpdump to finish processing before killing it. 
time.sleep(5)
tcpdump.send_signal(signal.SIGINT)
print("[+] Done!")