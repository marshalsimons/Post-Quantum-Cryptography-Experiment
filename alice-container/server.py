#!/usr/bin/env/python

#       Script to stand-up a TLS server able to received RSA-2048 and ML-DSA certificates.
#       Meat and potates of the lab are in client.py
#       By: Marshal Simons 12/06/2026

#Libraries for the TLS connection
import socket                                                           
import ssl                                                              

#Config file to centrall control iterations and ports.
from config import TOTAL_CONNECTIONS, RSA_PORT, MLDSA_PORT

#Creates connection to receive half of the iterations.
def createConnection(type, port, context, conectionTracker):
        #Initializes the socket to receive a TLS connection.
        s = socket.socket()                                                    
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR,1 )                
        s.bind(('', port))                                                       
        s.listen(5)   
        count = 0
        #Loops through half of the iterations, accepts and complete the connection than closes it.
        while count < TOTAL_CONNECTIONS / 2:
                c, addr = s.accept()                                           
                tlsConnection = context.wrap_socket(c, server_side = True)      
                
                #Progress tracking output in the terminal. 
                count += 1
                iteration = conectionTracker + count
                percent = ((iteration) / TOTAL_CONNECTIONS) * 100
                print(f"[+] Progress: {percent:.0f}%, Iteration: {iteration} ({type})", end='\r', flush=True)
                tlsConnection.close()                                          
                c.close()      
        s.close()      

#Configures the context for the RSA sockets.
rsaContext = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)                              
rsaContext.load_cert_chain(certfile="/certs/rsa.crt", keyfile="/certs/rsa.key")

#Configures the context for the ML-DSA sockets.
mldsaContext = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)                                
mldsaContext.load_cert_chain(certfile="/certs/mldsa.crt", keyfile="/certs/mldsa.key")

#Infinite loop so we can lanuch more tests from the client machine without having to rebuild the server.
while True:
        createConnection("RSA",  RSA_PORT, rsaContext, 0)
        createConnection("ML-DSA", MLDSA_PORT, mldsaContext, TOTAL_CONNECTIONS / 2)