from base64 import b64decode
from time import sleep
from tqdm import trange
import requests
import json
import os
import urllib.request


def load_json(fp:str="credential.json"):
    """
    Load a JSON file and return the contents.
    
    Args:
        fp (str): The file path to the JSON file to load.
    
    Returns:
        tuple: A tuple containing the values of "user", "pass", "status", and "login" from the JSON file.
    """
    with open(fp, "r") as f:
        _dict = json.load(f)
    # print(f"==>> _dict: {_dict}")
    return _dict["user"], _dict["pass"], _dict["status"], _dict["login"]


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


USER_, PASS_, STATUS_LINK, LOGIN_LINK = load_json()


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
    login_data['username'] = b64decode(_login_user).decode('utf-8')
    # # Uncomment This Block for see your "username"
    # print(f"==>> login_data['username']: {login_data['username']}")
    # print(f"==>> type(login_data['username']): {type(login_data['username'])}")
    login_data['password'] = b64decode(_login_pass).decode('utf-8')
    # # Uncomment for see your "password"
    # print(f"==>> login_data['password']: {login_data['password']}")
    # print(f"==>> type(login_data['password']): {type(login_data['password'])}")
    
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

if __name__ == '__main__':
    debug = False  # for comparing code with your last terminal output, Change this: True
    try:
        main(debug=debug)
        print(' Exiting ')
    except Exception as e:
        print("Exception:")
        print(f"==>> {e.args}")
        proxies = urllib.request.getproxies()
        print(f"==>> you are using proxy:\n{proxies}")
        print(' Exiting ')
    for i in trange(100, ascii=True):
        sleep(0.03)
