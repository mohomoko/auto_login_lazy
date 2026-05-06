import json
import requests
from check_log_in import run_main, main, STATUS_LINK, LOGOUT_LINK


SESSION = requests.Session()

def change_user():
    """
    Switch the active user in a circular manner.

    Reads all available users from "all_credentials.json" and the currently
    active user from "active_user.json". Switches to the next user in the
    sorted list (by numeric ID) and updates "active_user.json" with the new
    active user ID. If the current user is the last one, wraps around to the
    first user (circular switching).

    Args:
        None

    Returns:
        None

    Raises:
        FileNotFoundError: If either "all_credentials.json" or "active_user.json" does not exist.
        KeyError: If "active_user.json" doesn't contain the "active_id" key.
        ValueError: If the active user ID is not found in the list of available users.

    Notes:
        - Expected file structure for "all_credentials.json": JSON object with user IDs as keys (convertible to int)
        - Expected file structure for "active_user.json": JSON object with an "active_id" key
        - Prints debug information and the switch confirmation message to stdout
    """
    with open("all_credentials.json", "r") as f:
        users = json.load(f)

    with open("active_user.json", "r") as f:
        active = json.load(f)

    keys = sorted(users.keys(), key=int)
    print(f"{keys = }")
    current_index = keys.index(active["active_id"])
    print(f"{current_index = }")

    # get next user (circular)
    next_index = (current_index + 1) % len(keys)
    next_user_id = keys[next_index]
    print(f"{next_user_id = }")

    # save new active user
    with open("active_user.json", "w") as f:
        json.dump({"active_id": next_user_id}, f, indent=4)

    print(f"Switched user: {active['active_id']} → {next_user_id}")

def log_out():
    """
    Perform a logout operation for the current user session.

    Sends GET requests to the status and logout endpoints using a persistent
    session. First checks the status endpoint to verify the current session
    state, then proceeds to the logout endpoint to terminate the session.

    Args:
        None

    Returns:
        None

    Notes:
        - Uses the global SESSION object (requests.Session) for maintaining cookies/session state
        - Uses the global STATUS_LINK and LOG_OUT_LINK constants for endpoints
        - Assumes a 'Welcome ' string in the response indicates a successful login/session state
        - Prints the redirected URL, response status code, and welcome string presence to stdout
    """
    res = SESSION.get(STATUS_LINK)
    print(f"==>> Redirected to: {res.url}")
    print(f"==>> Response Code: {res.status_code}")
    print(f"{'Welcome ' in res.text = }")

    res = SESSION.get(LOGOUT_LINK)
    print(f"==>> Redirected to: {res.url}")
    print(f"==>> Response Code: {res.status_code}")
    print(f"{'Welcome ' in res.text = }")


if __name__ == "__main__":
    log_out()
    change_user()
    run_main(main=main, debug=True)