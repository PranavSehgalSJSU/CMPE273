import threading

class OrderState:
    PAID = "PAID"
    CREATED = "CREATED"
    SHIPPED = "SHIPPED"

class Order:
    def __init__(self, orderId):
        self.orderId = orderId
        self.currentVersion = 0
        self.status = OrderState.CREATED
        self.fencingToken = 0
        self.appliedVersions = set()
        self.pendingEvents = {}

class DistributedOrderProcessor:
    def __init__(self):
        self.orders = {}
        self.lock = threading.Lock()

    def getOrCreateOrder(self, orderId):
        if orderId not in self.orders:
            self.orders[orderId] = Order(orderId)
        return self.orders[orderId]

    def processEvent(self, orderId, version, status, fencingToken):
        with self.lock:
            order = self.getOrCreateOrder(orderId)
            print(f"Incoming: Order {orderId} \n\t Version: {version} \n\t Status: {status} \n\t Token: {fencingToken}")

            if fencingToken < order.fencingToken:
                print(f"Rejected: Stale worker detected. Token {fencingToken} < Current Token {order.fencingToken}")
                return False
            
            if fencingToken > order.fencingToken:
                order.fencingToken = fencingToken
                print(f"Fence Updated: Token set to {fencingToken}")

            if version in order.appliedVersions:
                print(f"Ignored: Duplicate event for version {version}")
                return True

            order.pendingEvents[version] = {"status": status, "fencingToken": fencingToken}
            self.flushPendingEvents(order)
            return True

    def flushPendingEvents(self, order):
        while (order.currentVersion + 1) in order.pendingEvents:
            nextVersion = order.currentVersion + 1
            event = order.pendingEvents.pop(nextVersion)
            
            order.currentVersion = nextVersion
            order.status = event["status"]
            order.appliedVersions.add(nextVersion)
            
            print(f"Applied: Order {order.orderId} \n\t Advanced to Version {order.currentVersion} \n\t Status: {order.status}")

        if order.pendingEvents:
            missingVer = order.currentVersion + 1
            print(f"\nPending : Waiting for missing version {missingVer}. \n\t Current version is {order.currentVersion}.")

if __name__ == "__main__":
    processor = DistributedOrderProcessor()

    print("\nVersioned Event Ordering :\n")
    processor.processEvent("Order-1", version=2, status=OrderState.PAID, fencingToken=1)
    processor.processEvent("Order-1", version=1, status=OrderState.CREATED, fencingToken=1)
    processor.processEvent("Order-1", version=2, status=OrderState.PAID, fencingToken=1)

    print("\n\nMissing Event Test : \n")
    processor.processEvent("Order-2", version=3, status=OrderState.SHIPPED, fencingToken=1)

    print("\n\nStale Worker Test : \n")
    processor.processEvent("Order-3", version=1, status=OrderState.CREATED, fencingToken=5)
    processor.processEvent("Order-3", version=2, status=OrderState.PAID, fencingToken=3)