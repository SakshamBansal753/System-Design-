from abc import ABC,abstractmethod
import time
from dataclasses import dataclass
from collections import deque
import threading
class RateLimitStrategy(ABC):
    @abstractmethod
    def allow(self)->bool:
        pass
class TokenBucketStrategy(RateLimitStrategy):
   def __init__(self,capacity:int,refill_rate:int):
       self.capacity=capacity
       self.refill_rate=refill_rate
       self.tokens=float(capacity)
       self.last_refill=time.monotonic()
       self.lock=threading.Lock()
   def _refill(self):
       now=time.monotonic()
       elapsed=now-self.last_refill
       new_tokens=elapsed*self.refill_rate
       self.tokens=min(self.capacity,self.tokens+new_tokens)
       self.last_refill=now
   def allow(self)->bool:
        with self.lock:
            self._refill()
            if self.tokens>=1:
                self.tokens-=1
                return True
            return False
class SlidingWindowStrategy(RateLimitStrategy):
    def __init__(self,capacity:int,window_size:int):
        self.capacity=capacity
        self.window_Size=window_size
        self.requests=deque()
        self.lock=threading.Lock()
    def allow(self)->bool:
        with self.lock:
            now=time.monotonic()
            while self.requests and now-self.requests[0]>=self.window_size:
                self.requests.popleft()
            if len(self.requests)<self.capacity:
                self.requests.append(now)
                return True
            return False
class FixedWindow(RateLimitStrategy):
    def __init__(self,capacity:int,window_size:int):
        self.capacity=capacity
        self.window_size=window_size
        self.request_count=0
        self.window_start=time.monotonic()
        self.lock=threading.Lock()
    def allow(self)->bool:
        with self.lock:
            now=time.monotonic()
            if now-self.window_start>=self.window_size:
                self.request_count=0
                self.window_start=now
            if self.request_count<self.capacity:
                self.request_count+=1
                return True
            return False

def test_token_bucket():
    strategy = TokenBucketStrategy(
        capacity=2,
        refill_rate=1
    )

    print(strategy.allow())  # True
    print(strategy.allow())  # True
    print(strategy.allow()) 
    print(strategy.allow())  
test_token_bucket()

        


            