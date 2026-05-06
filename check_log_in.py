from base64 import b64decode
from time import sleep
from tqdm import trange
import requests
import json
import os
import urllib.request


def load_links(fp="all_links.json"):
    """
    Load status, login, and logout links from a JSON file.

    Args:
        fp (str, optional): File path to the links JSON file. Defaults to "all_links.json".
            The JSON file should contain keys: "status", "login", and "logout".

    Returns:
        tuple: A tuple containing three strings: (status_link, login_link, logout_link)

    Raises:
        FileNotFoundError: If the specified file does not exist.
        KeyError: If the JSON file is missing any of the required keys.
        json.JSONDecodeError: If the file contains invalid JSON.
    """
    with open(fp, "r") as f:
        data = json.load(f)
    return data["status"], data["login"], data["logout"]


def load_active_user():
    """
    Load the username and password of the currently active user.

    Reads the active user ID from "active_user.json", then retrieves the
    corresponding user credentials from "all_credentials.json".

    Args:
        None

    Returns:
        tuple: A tuple containing two strings: (username, password)

    Raises:
        FileNotFoundError: If either "active_user.json" or "all_credentials.json" does not exist.
        KeyError: If "active_user.json" doesn't contain the "active_id" key, or if the
            active_id is not found in "all_credentials.json", or if the user object
            is missing "u" or "p" keys.
        json.JSONDecodeError: If either file contains invalid JSON.

    Notes:
        - Expected file structure for "active_user.json": {"active_id": "some_id"}
        - Expected file structure for "all_credentials.json": {"user_id": {"u": "username", "p": "password"}}
        - Uncomment the print statements for debugging user information
    """
    with open("active_user.json", "r") as f:
        active_id = json.load(f)["active_id"]

    with open("all_credentials.json", "r") as f:
        users = json.load(f)

    user = users[active_id]
    # # Uncomment to see your users info
    # print(f"{users = }")
    # print(f"{active_id = }")
    # print(f"{user = }")
    return user["u"], user["p"]


def clear_terminal():
    """
    Clear the terminal screen.
    
    This function uses the OS-specific command to clear the terminal screen.
    On Windows, it uses the 'cls' command, while on Unix-based systems, it uses the 'clear' command.
    
    Returns:
        None
    
    Note:
        Using this function may clear your last result needed for debugging!
    """
    os.system('cls' if os.name == 'nt' else 'clear')


STATUS_LINK, LOGIN_LINK, LOGOUT_LINK = load_links()
USER_, PASS_ = load_active_user()


def post_data_request(session, login_data):
    """
    Make a POST request to the login page with the provided login data.
    
    Args:
        session (requests.Session): The session object to use for the request.
        login_data (dict): A dictionary containing the username and password to use for the login.
    
    Returns:
        requests.Response: The response object from the POST request.
    
    Notes:
        The login data is expected to be encoded in base64 format.
        The function will decode the username and password from base64 before making the request.
    """
    _login_user, _login_pass = login_data['username'], login_data['password']
    login_data['username'] = b64decode(_login_user).decode('utf-8').strip()
    login_data['password'] = b64decode(_login_pass).decode('utf-8').strip()
    # # Uncomment for see your "username" and "password"
    # print(f"{login_data = }")  # Print/Checking Login Data
    login_action_url = LOGIN_LINK # login page url
    res = session.post(login_action_url, data=login_data)
    return res


def main(proxy=None, debug=False):
    """
    Main function to check if the user **is logged in** and **log in if not**.

    If no proxy is provided, it will start a session and log in using the default login data.
    If a proxy is provided, it will use the provided proxy to start a session and log in.

    Args:
        proxy (dict): A dictionary containing the http, https, and ftp proxy addresses.
        debug (bool): A flag to enable debugging output.

    Returns:
        None
    """
    if proxy is None:
        session, logged_in_condition = start_login_session(_debug=debug)
        i = 0
        while True:
            done = check_logging_status_and_then_log_in(session, logged_in_condition)
            i += 1
            if done:
                break
            sleep(7)
        print(f"logged-in after {i} try(s)".center(77, "-"))
    else:
        print(f"Using Proxy: {proxy}")
        session, logged_in_condition = start_login_session(proxy=proxy, _debug=debug)
        i = 0
        while True:
            done = check_logging_status_and_then_log_in(session, logged_in_condition)
            i += 1
            if done:
                break
            sleep(7)
        print(f"logged-in after {i} try(s)".center(77, "-"))


def check_logging_status_and_then_log_in(session, logged_in_condition):
    """
    Check if the user `is already logged` in and if not, log in using the default login data.

    Args:
        session (requests.Session): The session object to use for the request.
        logged_in_condition (bool): A flag indicating whether the user is already logged in or not.

    Returns:
        bool: A flag indicating whether the user was successfully logged in or not.
    """

    successful = True
    if not logged_in_condition:
        login_data = {
            "username": USER_,
            "password": PASS_,
        }
        res = post_data_request(session, login_data)
        print(f"==>> res.history:\n{res.history}")
        final_url = res.url
        print(f"==>> final_url: {final_url}")
        # print(f"==>> res.history[0].url: {res.history[0].url}")
        # print(f"==>> res.history[0].text: {res.history[0].text}")
        # print(f"==>> res.text: {res.text}")
        print(f"==>> res.status_code: {res.status_code}")
        # print(f"==>> final_res.text:\n{res.text}")
        successful = bool('You are logged in' in res.text)  # checked in res.text
        if successful:
            print(f"==>> successful login: {'✔ YES!' if successful else '✖ No!'}")
        else:
            print("Invalid uname|pass! try again")
    else:
        print("No need to login. Internet is Up!")
    return successful


def start_login_session(proxy=None, _debug=False):
    """
    Start a new login session with the provided proxy and debug flag.

    Args:
        proxy (dict): A dictionary containing the proxy addresses for http, https, and ftp.
        _debug (bool): A flag indicating whether to print debug messages or not.

    Returns:
        tuple: A tuple containing the session object and a flag indicating whether the user is already logged in or not.
    """

    session = requests.Session()
    if proxy is not None:
        session.proxies={
                'http': proxy['http'],
                'https': proxy['https'],
                'ftp': proxy['ftp'],
            }
    login_page_url = STATUS_LINK
    if not _debug:
        clear_terminal()
    print(f"==>> Connecting to: {login_page_url}")
    response = session.get(login_page_url)
    print(f"==>> Redirected to: {response.url}")
    print(f"==>> Response Code: {response.status_code}")
    # print(f"==>> response.text: {response.text}")
    logged_in_condition = bool('log off' in response.text)
    print(f"==>> Logged in? {'✅ YES!' if logged_in_condition else '❌ No!'}")
    return session, logged_in_condition

def run_main(main, debug):
    """
    Execute the main function with error handling and a loading animation.

    Attempts to run the provided main function with the given debug flag.
    If an exception occurs, it prints the error details and any proxy settings.
    After execution (whether successful or not), displays a loading animation
    before exiting.

    Args:
        main (callable): The main function to execute. This function should accept
            a `debug` keyword argument.
        debug (bool): Debug flag to pass to the main function. Controls verbose
            output or test mode.

    Returns:
        None

    Notes:
        - Displays 'Exiting' message after function completion
        - On exception: prints exception arguments and any configured system proxies
        - Shows a progress bar for 100 iterations with ASCII characters
        - Includes a 0.03 second delay between each progress bar update
        - Requires `urllib.request`, `time.sleep`, and `tqdm.trange` to be imported
          (trange from tqdm, sleep from time)
    """
    try:
        main(debug=debug)
        print(' Exiting ')
    except Exception as e:
        print("Exception:")
        print(f"==>> {e.args}")
        proxies = urllib.request.getproxies()
        print(f"==>> Are you using proxy? <<==:\n{proxies}")
        print(' Exiting ')
    for _ in trange(100, ascii=True):
        sleep(0.03)

if __name__ == '__main__':
    debug = False  # for comparing code with your last terminal output, Change this: True
    run_main(main, debug)
