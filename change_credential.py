import json
import requests
from check_log_in import run_main, main, STATUS_LINK, LOGOUT_LINK


SESSION = requests.Session()

def change_user():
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