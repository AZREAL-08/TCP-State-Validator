from enum import Enum

class States(Enum):
    """
    The 11 official TCP States, plus an ERROR state for invalid transitions.
    """
    CLOSED = "CLOSED"
    LISTEN = "LISTEN"
    SYN_SENT = "SYN_SENT"
    SYN_RECEIVED = "SYN_RECEIVED"
    ESTABLISHED = "ESTABLISHED"
    FIN_WAIT_1 = "FIN_WAIT_1"
    FIN_WAIT_2 = "FIN_WAIT_2"
    CLOSE_WAIT = "CLOSE_WAIT"
    LAST_ACK = "LAST_ACK"
    TIME_WAIT = "TIME_WAIT"
    
    # Special state used internally by the FSM logic
    ERROR = "ERROR" 

class Events(Enum):
    """
    Input events that trigger state changes in the TCP FSM.
    """
    # User-initiated commands
    USER_OPEN = "USER_OPEN"
    USER_CLOSE = "USER_CLOSE"
    PASSIVE_OPEN = "PASSIVE_OPEN"
    
    # Received Segments
    RCV_SYN = "RCV_SYN"
    RCV_ACK = "RCV_ACK"
    RCV_FIN = "RCV_FIN"
    RCV_SYN_ACK = "RCV_SYN_ACK"
    
    # Internal/System events
    TIMEOUT = "TIMEOUT"
    # A simplified event for RCV_ACK of a previously sent FIN
    RCV_ACK_OF_FIN = "RCV_ACK_OF_FIN"
    