from queue_manager import QueueManager
from storage import save_data, load_data

q = QueueManager()

# Test 1: enqueue
q.enqueue("ABC-123")
q.enqueue("XYZ-789")
print("Queue:", q.display_queue())
print("Size:", q.size())

# Test 2: peek (nikalta nahi)
print("Peek:", q.peek())
print("Size after peek:", q.size())

# Test 3: dequeue (FIFO)
print("Dequeue:", q.dequeue())
print("Queue now:", q.display_queue())

# Test 4: arrival aur departure
q.record_arrival("ABC-123")
print("Fee:", q.record_departure("ABC-123"))

# Test 5: JSON save aur load
save_data("parking_data.json", q.history)
print("Loaded:", load_data("parking_data.json"))

# Test 6: khaali queue
q.dequeue()
print("Empty dequeue:", q.dequeue())