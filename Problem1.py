import threading
import time
import random

# Shared resources
BUFFER_SIZE = 100  # 100 particles = 50 particle pairs
buffer = [None] * BUFFER_SIZE

# Semaphores and conditions
space = threading.Semaphore(50)  # 50 available slots (pairs)
lock = threading.Semaphore(1)    # Mutual exclusion for buffer access
s = threading.Semaphore(0)       # Number of available pairs for consumer
empty_cond = threading.Condition(lock)  # Buffer empty condition
full_cond = threading.Condition(lock)   # Buffer full condition
mismatch_lock = threading.Semaphore(1)  # For tracking mismatches

# Statistics
mismatched_pairs = 0
total_pairs_produced = 0
total_pairs_consumed = 0

def is_buffer_empty():
    """Check if buffer is completely empty"""
    return all(item is None for item in buffer)

def is_buffer_full():
    """Check if buffer is completely full"""
    return all(item is not None for item in buffer)

def find_consecutive_empty_slots():
    """Find two consecutive empty slots, return index or -1"""
    for i in range(BUFFER_SIZE - 1):
        if buffer[i] is None and buffer[i + 1] is None:
            return i
    return -1

def find_consecutive_filled_slots():
    """Find two consecutive filled slots, return index or -1"""
    for i in range(BUFFER_SIZE - 1):
        if buffer[i] is not None and buffer[i + 1] is not None:
            return i
    return -1

def check_for_mismatch(p1, p2):
    """Check if particles are from same producer (matching prefix)"""
    if p1 is None or p2 is None:
        return True
    # Extract producer IDs (format: P{producer_id}-{random_number})
    p1_prefix = p1.split('-')[0] if '-' in p1 else p1[:2]
    p2_prefix = p2.split('-')[0] if '-' in p2 else p2[:2]
    return p1_prefix != p2_prefix

def producer(producer_id):
    """Producer function: creates particle pairs and places them in buffer"""
    global buffer, total_pairs_produced
    
    while True:
        # Produce a particle pair
        p1 = f"P{producer_id}-{random.randint(1000, 9999)}"
        p2 = f"P{producer_id}-{random.randint(1000, 9999)}"
        
        print(f"Producer {producer_id}: Produced pair ({p1}, {p2})")
        
        # Wait for space for the entire pair
        space.acquire()  # Wait for first slot
        space.acquire()  # Wait for second slot
        
        # Acquire lock for buffer access
        lock.acquire()
        
        try:
            # Wait if buffer is completely full
            while is_buffer_full():
                print(f"Producer {producer_id}: Buffer FULL, waiting...")
                full_cond.wait()
            
            # Find two consecutive empty slots
            slot_index = find_consecutive_empty_slots()
            
            if slot_index == -1:
                # This shouldn't happen since we checked for space
                print(f"ERROR: Producer {producer_id}: No consecutive slots found despite having space!")
                # Release semaphores and try again
                space.release()
                space.release()
                continue
            
            # Place particles in consecutive slots
            buffer[slot_index] = p1
            buffer[slot_index + 1] = p2
            total_pairs_produced += 1
            
            print(f"Producer {producer_id}: Placed {p1} at [{slot_index}], {p2} at [{slot_index+1}]")
            print(f"Buffer fill: {sum(1 for item in buffer if item is not None)}/100 particles")
            
            # Notify consumer that buffer is no longer empty
            if sum(1 for item in buffer if item is not None) == 2:  # First pair added
                empty_cond.notify_all()
            
        finally:
            lock.release()
        
        # Signal that a pair is available (twice - one for each particle)
        s.release()  # Signal for first particle
        s.release()  # Signal for second particle
        
        # Simulate production time
        time.sleep(random.uniform(10, 20))

def consumer():
    """Consumer function: fetches particle pairs and packages them"""
    global buffer, mismatched_pairs, total_pairs_consumed
    
    while True:
        # Wait for at least two particles (a complete pair)
        s.acquire()  # Wait for first particle
        s.acquire()  # Wait for second particle
        
        # Acquire lock for buffer access
        lock.acquire()
        
        try:
            # Wait if buffer is completely empty (shouldn't happen with s semaphore, but safety check)
            while is_buffer_empty():
                print("Consumer: Buffer EMPTY, waiting...")
                empty_cond.wait()
            
            # Find a pair in consecutive slots
            slot_index = find_consecutive_filled_slots()
            
            if slot_index == -1:
                # This means particles are mismatched/scattered
                print("WARNING: No consecutive pairs found! Checking for mismatches...")
                
                # Find any two particles (not necessarily consecutive)
                filled_indices = [i for i, item in enumerate(buffer) if item is not None]
                
                if len(filled_indices) >= 2:
                    i1, i2 = filled_indices[0], filled_indices[1]
                    p1 = buffer[i1]
                    p2 = buffer[i2]
                    
                    # Check for mismatch
                    if check_for_mismatch(p1, p2):
                        mismatch_lock.acquire()
                        mismatched_pairs += 1
                        mismatch_lock.release()
                        
                        print(f"ALERT: MISMATCHED PAIR! {p1} (slot {i1}) and {p2} (slot {i2})")
                        print(f"Total mismatched pairs so far: {mismatched_pairs}")
                    
                    # Fetch them anyway (or handle error)
                    buffer[i1] = None
                    buffer[i2] = None
                    total_pairs_consumed += 1
                    
                    print(f"Consumer: Fetched {p1} from [{i1}], {p2} from [{i2}]")
                    print(f"Consumer: Packaging pair ({p1}, {p2}) - NOTE: MAY BE MISMATCHED!")
                else:
                    # Shouldn't reach here with s semaphore
                    print("ERROR: Consumer found <2 particles despite semaphore")
                    continue
            else:
                # Normal case: consecutive pair found
                p1 = buffer[slot_index]
                p2 = buffer[slot_index + 1]
                
                # Check for mismatch even in consecutive slots (shouldn't happen with proper locking)
                if check_for_mismatch(p1, p2):
                    mismatch_lock.acquire()
                    mismatched_pairs += 1
                    mismatch_lock.release()
                    
                    print(f"ALERT: CONSECUTIVE MISMATCH! {p1} and {p2}")
                
                # Clear the slots
                buffer[slot_index] = None
                buffer[slot_index + 1] = None
                total_pairs_consumed += 1
                
                print(f"Consumer: Fetched {p1} from [{slot_index}], {p2} from [{slot_index+1}]")
                print(f"Consumer: Packaging and shipping pair ({p1}, {p2})")
            
            print(f"Buffer fill: {sum(1 for item in buffer if item is not None)}/100 particles")
            
            # Notify producers that buffer is no longer full
            if not is_buffer_full():
                full_cond.notify_all()
                
        finally:
            lock.release()
        
        # Signal that two spaces are now available
        space.release()  # Signal for first slot
        space.release()  # Signal for second slot
        
        # Simulate packaging time
        time.sleep(random.uniform(10, 20))

def monitor():
    """Monitor thread to display system status"""
    while True:
        time.sleep(2)
        with lock:
            filled = sum(1 for item in buffer if item is not None)
            pairs = filled // 2
            status = []
            
            if is_buffer_empty():
                status.append("EMPTY")
            elif is_buffer_full():
                status.append("FULL")
            else:
                status.append(f"{filled}/100 particles")
            
            # Check for fragmentation (non-consecutive particles)
            fragmented = False
            for i in range(BUFFER_SIZE - 1):
                if buffer[i] is not None and buffer[i + 1] is None:
                    # Check if there's another particle later
                    for j in range(i + 2, BUFFER_SIZE):
                        if buffer[j] is not None:
                            fragmented = True
                            break
            
            mismatch_lock.acquire()
            mismatch_count = mismatched_pairs
            mismatch_lock.release()
            
            print("\n" + "="*50)
            print("SYSTEM MONITOR:")
            print(f"Buffer: {', '.join(status)}")
            print(f"Fragmented: {'YES' if fragmented else 'NO'}")
            print(f"Mismatched pairs: {mismatch_count}")
            print(f"Total produced: {total_pairs_produced}")
            print(f"Total consumed: {total_pairs_consumed}")
            print("="*50 + "\n")

def main():
    # Create and start multiple producers
    num_producers = 3
    producers = []
    
    for i in range(num_producers):
        p = threading.Thread(target=producer, args=(i,), daemon=True)
        producers.append(p)
        p.start()
    
    # Create and start single consumer
    c = threading.Thread(target=consumer, daemon=True)
    c.start()
    
    # Create monitor thread
    m = threading.Thread(target=monitor, daemon=True)
    m.start()
    
    # Let the system run
    print("System running with monitoring... Press Ctrl+C to stop.")
    print("Producers: P0, P1, P2 (check for P0-XXXX format matches)")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n" + "="*50)
        print("FINAL STATISTICS:")
        print(f"Total mismatched pairs: {mismatched_pairs}")
        print(f"Total pairs produced: {total_pairs_produced}")
        print(f"Total pairs consumed: {total_pairs_consumed}")
        print("Stopping simulation...")
        print("="*50)

if __name__ == "__main__":
    main()