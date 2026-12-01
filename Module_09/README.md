# Instructions for running both services
    In 3 seperate terminals, go to Module_09 and run(in order):
        python paymentService.py
        python checkoutService.py
        python runLab.py

# Simple architecture diagram.
![](./imgs/Module09ArcDiagram.png)

# Example of a successful request.
![](./imgs/SuccessReq.png)

# Evidence of the timeout failure.
![](./imgs/TimeoutFailure.png)

# Logs or metrics showing the failure.
![](./imgs/Logs.png)
![](./imgs/Logs2.png)
![](./imgs/Logs3.png)

# Evidence that the system recovers after the delay is removed.
![](./imgs/Recovery.png)

# Screenshots, terminal output, or logs showing the implementation working.
Screenshots included above

# A short 3–5 sentence reflection answering:
"How do logs, traces, and metrics help diagnose failures in a distributed system?"

Metrics track error counts, failure rates, and slow response times to show when trouble starts. 
Traces use a shared ID to follow one request across services and show where it slowed down or timed out. 
Logs record exact step details, error messages, and timing. Together, they help you spot issues fast and confirm recovery after a fix.