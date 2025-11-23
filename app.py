from flask import Flask, render_template, redirect, url_for, request
from enums import States, Events
from tcp_fsm import Connection # Import your logic

app = Flask(__name__)

# --- Global State Management ---
# In a real application, this would use a session or a database.
# For simplicity, we use a global variable for one simulated connection.
global_connection = Connection("WEB_CONN_01")
all_events = [e.name for e in Events]


@app.route('/', methods=['GET'])
def index():
    """Renders the main page showing the current state and event buttons."""
    
    # Pass the current state and all possible events to the HTML template
    current_state_name = global_connection.current_state.name
    
    # We can also pass a message for feedback
    message = request.args.get('message', 'Awaiting next event.')
    
    return render_template(
        'index.html',
        current_state=current_state_name,
        all_events=all_events,
        conn_id=global_connection.id,
        message=message
    )


@app.route('/process/<event_name>', methods=['POST'])
def process_event(event_name):
    """Handles the user clicking an event button."""
    
    try:
        # Convert the string from the URL to the Events Enum
        event = Events[event_name]
        
        # Process the event using the DFA logic
        success = global_connection.process_event(event)
        
        # Set feedback message based on the result
        if success:
            message = f"Transition successful! New state: {global_connection.current_state.name}"
        else:
            message = f"PROTOCOL VIOLATION! '{event_name}' is illegal in state '{global_connection.current_state.name}'. Packet dropped."
            
    except KeyError:
        message = f"ERROR: Invalid event '{event_name}'."
        
    # Redirect back to the main page to update the display
    return redirect(url_for('index', message=message))


if __name__ == '__main__':
    # You will need to install Flask: pip install Flask
    print("Running Flask app. Access at http://127.0.0.1:5000/")
    app.run(debug=True)