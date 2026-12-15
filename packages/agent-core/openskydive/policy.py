from enum import Enum


class Risk(str, Enum):
    SAFE = "safe"
    APPROVAL_REQUIRED = "approval_required"
    BLOCKED = "blocked"


APPROVAL_ACTIONS = {
    "send_message",
    "delete_file",
    "purchase",
    "submit_form",
    "change_settings",
    "execute_shell",
}

BLOCKED_ACTIONS = {
    "disable_security",
    "steal_credentials",
    "unauthorized_access",
}


def assess_action(action: str) -> Risk:
    if action in BLOCKED_ACTIONS:
        return Risk.BLOCKED

    if action in APPROVAL_ACTIONS:
        return Risk.APPROVAL_REQUIRED

    return Risk.SAFE
