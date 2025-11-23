from enums import States, Events

# --- The DFA Transition Table (δ) ---
# This dictionary represents the formal transition function:
# (Current State, Input Event) -> Next State
# Rules are based on RFC 793. If a transition is not defined, it is a protocol error.

TCP_TRANSITION_TABLE = {
    # 1. CLOSED State Transitions
    States.CLOSED: {
        Events.USER_OPEN: States.SYN_SENT,       # Client initiates active open
        Events.PASSIVE_OPEN: States.LISTEN,      # Server waits for connection
    },
    
    # 2. LISTEN State Transitions (Server waits for SYN)
    States.LISTEN: {
        Events.RCV_SYN: States.SYN_RECEIVED,     # Received SYN, send SYN-ACK
        Events.USER_CLOSE: States.CLOSED,        # User cancels listen
    },
    
    # 3. SYN_SENT State Transitions (Client waits for SYN-ACK)
    States.SYN_SENT: {
        Events.RCV_SYN_ACK: States.ESTABLISHED,  # Successful handshake
        Events.RCV_SYN: States.SYN_RECEIVED,     # Simultaneous open (rare)
        Events.TIMEOUT: States.CLOSED,           # Failed to get response
    },
    
    # 4. SYN_RECEIVED State Transitions (After receiving SYN)
    States.SYN_RECEIVED: {
        Events.RCV_ACK: States.ESTABLISHED,      # Received final ACK of handshake
        Events.USER_CLOSE: States.FIN_WAIT_1,    # Simultaneous close
    },
    
    # 5. ESTABLISHED State Transitions (Data Transfer)
    States.ESTABLISHED: {
        Events.USER_CLOSE: States.FIN_WAIT_1,    # Active close (client initiates)
        Events.RCV_FIN: States.CLOSE_WAIT,       # Passive close (server receives FIN)
    },
    
    # 6. FIN_WAIT_1 State Transitions (Waiting for ACK of FIN)
    States.FIN_WAIT_1: {
        Events.RCV_ACK: States.FIN_WAIT_2,       # Received ACK for our FIN
        Events.RCV_FIN: States.TIME_WAIT,        # Simultaneous close
    },
    
    # 7. FIN_WAIT_2 State Transitions (Waiting for FIN from remote side)
    States.FIN_WAIT_2: {
        Events.RCV_FIN: States.TIME_WAIT,        # Received FIN, ready to close
    },
    
    # 8. CLOSE_WAIT State Transitions (Remote closed, we must close too)
    States.CLOSE_WAIT: {
        Events.USER_CLOSE: States.LAST_ACK,      # User closes their side
    },
    
    # 9. LAST_ACK State Transitions (Waiting for ACK of our FIN)
    States.LAST_ACK: {
        Events.RCV_ACK: States.CLOSED,           # Received final ACK, connection is over
    },
    
    # 10. TIME_WAIT State Transitions (Wait for safety period)
    States.TIME_WAIT: {
        Events.TIMEOUT: States.CLOSED,           # Timer expires, transition to CLOSED
    },
}

# --- Connection Simulator Class ---

class Connection:
    def __init__(self, conn_id):
        self.id = conn_id
        # Start at the initial state: CLOSED
        self.current_state = States.CLOSED
        
    def process_event(self, event: Events) -> bool:
        """
        Processes an event using the DFA logic. 
        Returns True if a valid transition occurred, False otherwise (Protocol Violation).
        """
        
        # 1. Look up the transition rules for the current state
        state_transitions = TCP_TRANSITION_TABLE.get(self.current_state)
        
        if not state_transitions:
            print(f"[{self.id} | Alert] State {self.current_state.name} has no defined transitions.")
            return False

        # 2. Look up the next state. Defaults to ERROR if the event is not defined.
        next_state = state_transitions.get(event, States.ERROR) 
        
        # 3. Handle the result
        if next_state == States.ERROR:
            # Protocol Violation: An illegal event was received for the current state
            print(f"[{self.id} | PROTOCOL VIOLATION!] Invalid transition: ({self.current_state.name}, {event.name}). Packet dropped.")
            # The state remains unchanged, simulating a resilient firewall/kernel
            return False
        else:
            # Valid Transition
            print(f"[{self.id} | Transition] {self.current_state.name} + {event.name} -> {next_state.name}")
            self.current_state = next_state
            return True