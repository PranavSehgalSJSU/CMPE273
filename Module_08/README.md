# Instructions for running the program.
    Open folder Module 8 & run "python RepCon.py"

# Simple architecture diagram.
    ![](./imgs/Module8ArcDiagram.png)

# Evidence of successful replication.
    ![](./imgs/SucReplication.png)

# Evidence of the stale-read test.
    ![](./imgs/StaleRead.png)

# Evidence that replicas converge after replication resumes.
    ![](./imgs/ConvergeAfterResume.png)

# Screenshots, logs, or terminal output showing the implementation working.
    ![](./imgs/FullRUn.png)

# A short 3–5 sentence reflection answering:
    "What tradeoff exists between reading quickly from a replica and guaranteeing that the reader sees the latest value?"

    Reading from a nearby copy of the data is fast & takes pressure off the main copy while. Howevr updates take a time, so the copy might not be up to date. While always waiting for the newest update keeps the answer accurate, but it makes reading slower. Because of this, systems often pick speed for casual checks and accuracy when exact counts matter.
