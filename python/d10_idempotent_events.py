"""Drill 10: process webhook events exactly once."""


class EventProcessor:
    def __init__(self, handler):
        self.handler = handler
        self.done = set()  # in production this is a unique-keyed table, not memory

    def process(self, event):
        """Returns "processed" or "duplicate". A failing handler leaves the event retryable."""
        event_id = event["id"]
        if event_id in self.done:
            return "duplicate"
        self.handler(event)  # if this raises, the id is not recorded and a redelivery retries it
        self.done.add(event_id)
        return "processed"
