import threading
import time

# Semaphore initialization
a = threading.Semaphore(1)  # Process 1 can start
b = threading.Semaphore(0)  # Process 2 waits
c = threading.Semaphore(0)  # Process 3 waits

# Shared output
output = []

def process1():
    """Process 1: Prints H and E"""
    a.acquire()  # wait(a) - gets initial permit
    output.append("H")
    output.append("E")
    # Signal Process 2 twice for two L's
    b.release()  # signal(b)
    b.release()  # signal(b)
    # Block itself forever
    a.acquire()  # wait(a) - will block

def process2():
    """Process 2: Prints L twice"""
    b.acquire()  # wait(b) - first L
    output.append("L")
    b.acquire()  # wait(b) - second L  
    output.append("L")
    # Signal Process 3
    c.release()  # signal(c)
    # Block itself forever
    b.acquire()  # wait(b) - will block

def process3():
    """Process 3: Prints O"""
    c.acquire()  # wait(c)
    output.append("O")
    # Block itself forever
    c.acquire()  # wait(c) - will block

# Create and start threads
t1 = threading.Thread(target=process1)
t2 = threading.Thread(target=process2)
t3 = threading.Thread(target=process3)

print("Starting processes to print HELLO...")
t1.start()
t2.start()
t3.start()

# Wait for threads to finish (they'll block after printing)
time.sleep(0.5)

# Show result
result = ''.join(output)
print(f"Output: {result}")

if result == "HELLO":
    print("SUCCESS: Printed 'HELLO' exactly once!")
else:
    print(f"ERROR: Got '{result}' instead")