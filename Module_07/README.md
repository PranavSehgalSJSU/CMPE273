# Instructions for running the program.
    --> run "python simulation.py" to run file and required tests

# Example of correct event ordering :
![](./imgs/EventOrdering.png)

# Evidence of duplicate handling :
![](./imgs/DuplicatHandle.png)

# Evidence of the missing-event case :
![](./imgs/MissingEvent.png)

# Evidence of stale-worker rejection :
![](./imgs/StaleWorker.png) 

# Screenshots, logs, or terminal output showing the implementation working
Included above

# A short 3–5 sentence reflection answering:
    Why are timestamps alone not enough to guarantee correct event ordering in a distributed system?
    

    Computer clocks naturally drift apart and never run at the exact same speed, meaning timestamps across different machines can be outta sync.
    If two events happen at the same time on different computers, a timestamp can't tell you which one occured first.
    Due to this, distributed systems use version numbers or sequence counters instead of wall clock time to keep events in the correct order.
